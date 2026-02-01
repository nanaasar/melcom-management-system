from rest_framework import permissions


class IsAdminOrBranchManager(permissions.BasePermission):
    """
    Custom permission to allow only Admins and Branch Managers
    """
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and
            request.user.role in ['ADMIN', 'BRANCH_MANAGER']
        )


class IsCashier(permissions.BasePermission):
    """
    Permission for cashiers and above
    """
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and
            request.user.can_process_sales
        )


class IsInventoryOfficer(permissions.BasePermission):
    """
    Permission for inventory officers and above
    """
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and
            request.user.can_manage_inventory
        )
