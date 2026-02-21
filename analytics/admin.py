from django.contrib import admin
from .models import CropClaim, UserProfile

admin.site.register(UserProfile)
from django.utils.html import format_html

@admin.register(CropClaim)
class CropClaimAdmin(admin.ModelAdmin):
    # Change 'farmer_name' to 'user' or use a custom method
    list_display = ('user', 'crop_type', 'image_preview', 'condition', 'damage_percentage', 'claim_status', 'claim_amount', 'created_at')
    
    # Enable filtering by Status and Crop Type as requested
    list_filter = ('condition', 'claim_status', 'crop_type', 'damage_level')
    
    # Search functionality
    search_fields = ('user__username', 'crop_type', 'image_hash')

    # Allow Admin to add remarks (making other fields read-only ensures integrity if needed)
    readonly_fields = ('damage_percentage', 'damage_level', 'confidence_score', 'image_hash', 'claim_amount', 'image_preview_large')
    fields = ('user', 'crop_type', 'image', 'image_preview_large', 'condition', 'claim_status', 'damage_percentage', 'damage_level', 'confidence_score', 'claim_amount', 'admin_remark', 'image_hash')

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width: 50px; height: 50px; object-fit: cover;" />', obj.image.url)
        return "-"
    image_preview.short_description = 'Image'

    def image_preview_large(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-width: 300px; max-height: 300px;" />', obj.image.url)
        return "-"
    image_preview_large.short_description = 'Image Preview'

    def get_farmer(self, obj):
        return obj.user.username
    get_farmer.short_description = 'Farmer'

    def get_hash_short(self, obj):
        return obj.image_hash[:10] + '...' if obj.image_hash else '-'
    get_hash_short.short_description = 'Image Hash'

# --- Custom User Admin to view Hashed Passwords ---
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin

# Unregister the default User admin
admin.site.unregister(User)

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'get_password_hash', 'is_staff')
    
    def get_password_hash(self, obj):
        return obj.password[:20] + '...' # Show first 20 chars of hash
    get_password_hash.short_description = 'Password (Hash)'