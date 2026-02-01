from rest_framework import serializers
from django.db import transaction
from django.utils import timezone
from .models import Sale, SaleItem, SaleReturn, SaleReturnItem
from inventory.models import Inventory


class SaleItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku = serializers.CharField(source='product.sku', read_only=True)
    
    class Meta:
        model = SaleItem
        fields = ['id', 'product', 'product_name', 'product_sku', 'quantity', 
                  'unit_price', 'discount_percent', 'discount_amount', 'line_total']
        read_only_fields = ['line_total', 'discount_amount']


class SaleSerializer(serializers.ModelSerializer):
    items = SaleItemSerializer(many=True, read_only=True)
    cashier_name = serializers.CharField(source='cashier.get_full_name', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)
    
    class Meta:
        model = Sale
        fields = '__all__'
        read_only_fields = ['subtotal', 'total_amount', 'change_amount', 'sale_date']


class SaleCreateSerializer(serializers.ModelSerializer):
    items = SaleItemSerializer(many=True)
    
    class Meta:
        model = Sale
        fields = ['receipt_number', 'branch', 'cashier', 'customer_name', 'customer_phone',
                  'tax_amount', 'discount_amount', 'amount_paid', 'payment_method', 
                  'payment_reference', 'notes', 'items']
    
    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("Sale must have at least one item")
        return items
    
    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop('items')
        sale = Sale.objects.create(**validated_data)
        
        # Create sale items and update inventory
        for item_data in items_data:
            sale_item = SaleItem.objects.create(sale=sale, **item_data)
            
            # Decrease inventory
            try:
                inventory = Inventory.objects.select_for_update().get(
                    product=item_data['product'],
                    branch=sale.branch
                )
                
                if inventory.available_quantity < item_data['quantity']:
                    raise serializers.ValidationError(
                        f"Insufficient stock for {item_data['product'].name}. "
                        f"Available: {inventory.available_quantity}"
                    )
                
                inventory.quantity_on_hand -= item_data['quantity']
                inventory.last_sale_date = timezone.now()
                inventory.save()
                
            except Inventory.DoesNotExist:
                raise serializers.ValidationError(
                    f"Product {item_data['product'].name} not found in branch inventory"
                )
        
        # Calculate totals
        sale.calculate_totals()
        sale.save()
        
        return sale


class SaleReturnItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='sale_item.product.name', read_only=True)
    
    class Meta:
        model = SaleReturnItem
        fields = ['id', 'sale_item', 'product_name', 'quantity', 'refund_amount']


class SaleReturnSerializer(serializers.ModelSerializer):
    items = SaleReturnItemSerializer(many=True, read_only=True)
    original_receipt = serializers.CharField(source='original_sale.receipt_number', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.get_full_name', read_only=True)
    
    class Meta:
        model = SaleReturn
        fields = '__all__'
        read_only_fields = ['return_date']


class SaleReturnCreateSerializer(serializers.ModelSerializer):
    items = SaleReturnItemSerializer(many=True)
    
    class Meta:
        model = SaleReturn
        fields = ['return_number', 'original_sale', 'branch', 'processed_by', 
                  'reason', 'refund_amount', 'refund_method', 'items']
    
    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop('items')
        sale_return = SaleReturn.objects.create(**validated_data)
        
        # Create return items and update inventory
        for item_data in items_data:
            SaleReturnItem.objects.create(sale_return=sale_return, **item_data)
            
            # Add back to inventory
            inventory = Inventory.objects.get(
                product=item_data['sale_item'].product,
                branch=sale_return.branch
            )
            inventory.quantity_on_hand += item_data['quantity']
            inventory.save()
        
        return sale_return
