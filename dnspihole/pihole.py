##
## Wrapper for REST API for PiHole v6
## This is an ultra-stripped-down version of pihole6api from
##   https://github.com/sbarbett/pihole6api.git
##

import requests
#import json
import sys
import logging


class PiHole6:
    def __init__(self, base_url, password):
        self.base_url = base_url.rstrip('/')
        self.passwd = password
        self.session_id = None
        self.csrf_token = None
        self.logger = logging.getLogger('pihole6api')
        self.session = requests.Session()
        self.auth()

    def auth(self):
        auth_url = self.base_url + '/api/auth'
        payload = {'password': self.passwd}

        resp = self.session.post(auth_url, json=payload)
        if resp.status_code == 200:
            data = resp.json()
            if ("session" in data and data["session"]["valid"] and
                data["session"]["validity"] > 0):
                self.session_id = data["session"]["sid"]
                self.csrf_token = data["session"]["csrf"]
                self.validity = data["session"]["validity"]
                self.logger.debug("Authentication successful")
                return  # Successful authentication
            else:
                msg = data["session"].get('message', 'Unknown auth failure')
                self.logger.error(msg)
        else:
            msg = f'AUTH failed {resp.status_code} - reason: {resp.reason}'
            self.logger.error(msg)

    def get_queries(self, cursor=None, length=100,
                    from_ts=None, until_ts=None,  
                    client_ip=None, client_name=None,
                    domain=None, dns_type=None, **kwargs):
        url = self.base_url + '/api/queries'
        headers = {
            "X-FTL-SID": self.session_id,
            "X-FTL-CSRF": self.csrf_token
        }

        params = {
            "cursor": cursor,   # or use start?
            "length": length,
            "from": from_ts,
            "until": until_ts,
            "domain": domain,
            "client_ip": client_ip,
            "client_name": client_name,
            "type": dns_type
        }
        # Remove any parameters that are None
        params = {k: v for k,v in params.items() if v is not None}

        resp =  self.session.get(url, params=params, headers=headers)
        if resp.status_code == 200:
            return resp.json()
        else:
            return {'error': f'HTTP {resp.status_code} {resp.reason}'}


def test(host, passwd, client, dns_type):
    base = f'http://{host}/'
    handle = PiHole6(base, passwd)
    print('IP=', client)
    x = handle.get_queries(client_ip=client, dns_type=dns_type)
    for i in x['queries']:
        obj = {}
        obj['start'] = i['time']
        obj['type'] = i['type']
        obj['host'] = i['domain']
        obj['src']  = i['client']['ip']
        obj['status']  = i['status']
        print (obj)


if __name__ == "__main__" :
    if len(sys.argv) >= 5:
        (host, passwd, client, dns_type) = sys.argv[1:5]
    elif len(sys.argv) == 4:
        (host, passwd, client) = sys.argv[1:4]
        dns_type = None
    elif len(sys.argv) == 3:
        (host, passwd) = sys.argv[1:3]
        client=None
        dns_type = None
    if len(sys.argv) < 3:
        print('call with args: (host, passwd, client, dns_type)')
    test(host, passwd, client, dns_type)
        
