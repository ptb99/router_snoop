##
## custom manage.py command to fill in new DB field for existing IPs
##

from django.core.management import BaseCommand
from ...models import IpAddr
import ipaddress

class Command(BaseCommand):

    def handle(self, *args, **options):
        # no args/options to parse
        self.do_update()

    def do_update(self):
        for obj in IpAddr.objects.all():
            obj.ip_num = int(ipaddress.ip_address(obj.ip))
            obj.save(update_fields=["ip_num"])
