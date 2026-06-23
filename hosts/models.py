from django.db import models
import ipaddress

# Create your models here.

class MacAddr(models.Model):
    mac = models.CharField(max_length=20)
    vendor = models.CharField(max_length=200)
    label = models.CharField(max_length=100)

    def __str__(self):
        return self.mac


class IpAddr(models.Model):
    ip = models.GenericIPAddressField(protocol="IPv4", unique=True)
    ip_num = models.BigIntegerField(
        null=True,
        db_index=True,
        editable=False
    )

    def save(self, *args, **kwargs):
        self.ip_num = int(ipaddress.ip_address(self.ip))
        super().save(*args, **kwargs)

    class Meta:
        ordering = ["ip_num"]

    def __str__(self):
        return str(self.ip)


class HostName(models.Model):
    host = models.CharField(max_length=64)

    def __str__(self):
        return self.host


class Binding(models.Model):
    mac = models.ForeignKey(MacAddr, on_delete=models.CASCADE)
    ip = models.ForeignKey(IpAddr, on_delete=models.CASCADE)
    name = models.ForeignKey(HostName, on_delete=models.CASCADE)
    start = models.DateTimeField('DHCP assigned')

    def __str__(self):
        return self.name.host
