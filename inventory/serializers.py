from rest_framework import serializers
from .models import (
    Branch, Category, Product, Inventory,
    StockAdjustment, StockTransfer, StockReceipt, StockReceiptItem
)


class BranchSerializer(serializers.ModelSerializer):
    manager_name = serializers.CharField(source='manager.get_full_name', read_only=True)
    
    class Meta:
        model = Branch
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class CategorySerializer(serializers.ModelSerializer):
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    
    class Meta:
        model = Category
        fields = '__all__'
        read_only_fields = ['created_at']


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    total_stock = serializers.SerializerMethodField()
    inventory_by_branch = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']
    
    def get_total_stock(self, obj):
        """Calculate total stock across all branches"""
        return sum(inv.quantity_on_hand for inv in obj.inventory.all())
    
    def get_inventory_by_branch(self, obj):
        """Get inventory details for all branches"""
        if self.context.get('include_inventory'):
            inventories = obj.inventory.select_related('branch').all()
            return [{
                'branch_name': inv.branch.name,
                'branch_code': inv.branch.code,
                'quantity_on_hand': inv.quantity_on_hand
            } for inv in inventories]
        return None


class InventorySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku = serializers.CharField(source='product.sku', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    available_quantity = serializers.IntegerField(read_only=True)
    is_below_reorder_level = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Inventory
        fields = '__all__'
        read_only_fields = ['updated_at']


class StockAdjustmentSerializer(serializers.ModelSerializer):
    adjusted_by_name = serializers.CharField(source='adjusted_by.get_full_name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.get_full_name', read_only=True)
    product_name = serializers.CharField(source='inventory.product.name', read_only=True)
    branch_name = serializers.CharField(source='inventory.branch.name', read_only=True)
    
    class Meta:
        model = StockAdjustment
        fields = '__all__'
        read_only_fields = ['created_at']


class StockTransferSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    from_branch_name = serializers.CharField(source='from_branch.name', read_only=True)
    to_branch_name = serializers.CharField(source='to_branch.name', read_only=True)
    requested_by_name = serializers.CharField(source='requested_by.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = StockTransfer
        fields = '__all__'
        read_only_fields = ['requested_date', 'approved_date', 'completed_date']


class StockReceiptItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    
    class Meta:
        model = StockReceiptItem
        fields = '__all__'


class StockReceiptSerializer(serializers.ModelSerializer):
    items = StockReceiptItemSerializer(many=True, read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    received_by_name = serializers.CharField(source='received_by.get_full_name', read_only=True)
    
    class Meta:
        model = StockReceipt
        fields = '__all__'
        read_only_fields = ['received_date']


class StockReceiptCreateSerializer(serializers.ModelSerializer):
    items = StockReceiptItemSerializer(many=True)
    
    class Meta:
        model = StockReceipt
        fields = ['receipt_number', 'branch', 'supplier_name', 'supplier_invoice', 
                  'received_by', 'notes', 'items']
    
    def create(self, validated_data):
        items_data = validated_data.pop('items')
        receipt = StockReceipt.objects.create(**validated_data)
        
        total = 0
        for item_data in items_data:
            StockReceiptItem.objects.create(receipt=receipt, **item_data)
            total += item_data['unit_cost'] * item_data['quantity']
        
        receipt.total_amount = total
        receipt.save()
        
        # Update inventory
        for item_data in items_data:
            inventory, created = Inventory.objects.get_or_create(
                product=item_data['product'],
                branch=receipt.branch,
                defaults={'quantity_on_hand': 0}
            )
            inventory.quantity_on_hand += item_data['quantity']
            inventory.last_restock_date = receipt.received_date
            inventory.save()
        
        return receipt
