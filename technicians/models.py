from django.db import models
from django.contrib.auth.models import User

class StatusHistory(models.Model):
    technician = models.ForeignKey(User, on_delete=models.CASCADE, related_name='status_histories')
    service_request = models.ForeignKey('customers.ServiceRequest', on_delete=models.CASCADE, related_name='status_histories')
    status = models.CharField(max_length=100)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.service_request} - {self.status} by {self.technician} on {self.updated_at}"