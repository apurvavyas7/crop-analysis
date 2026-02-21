from django.db import models
from django.contrib.auth.models import User

class CropClaim(models.Model):
    CROP_CHOICES = [
        ('wheat', 'Wheat'),
        ('rice', 'Rice'),
        ('corn', 'Corn'),
        ('soybean', 'Soybean'),
        ('cotton', 'Cotton'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    crop_type = models.CharField(max_length=50) # Removed choices to allow custom input
    image = models.ImageField(upload_to='crop_photos/') 
    condition = models.CharField(max_length=100, default='Unknown')
    claim_status = models.CharField(max_length=20, default='Submitted', choices=[
        ('Submitted', 'Submitted'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected')
    ])
    damage_percentage = models.FloatField(default=0.0)
    damage_level = models.CharField(max_length=20, default='Low')
    confidence_score = models.FloatField(default=0.0)
    claim_amount = models.FloatField(default=0.0)
    admin_remark = models.TextField(blank=True, null=True)
    image_hash = models.CharField(max_length=64, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.crop_type}"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    farm_latitude = models.FloatField(blank=True, null=True, help_text="Latitude of the farm")
    farm_longitude = models.FloatField(blank=True, null=True, help_text="Longitude of the farm")
    
    def __str__(self):
        return f"Profile for {self.user.username}"

# Signal to create UserProfile when User is created
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    try:
        instance.userprofile.save()
    except UserProfile.DoesNotExist:
        UserProfile.objects.create(user=instance)