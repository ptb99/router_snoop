from django.shortcuts import render
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

import urllib.parse             # for quote()
import datetime

# Create your views here.
from .models import PiHoleAdmin
from .pihole import PiHole6


# 25 is decent num of entries per page, use a default length of 10 pages
PAGESIZE = 25
QUERYLEN = 250
## better would be to map Paginator to start=N param and page on server-side


def get_pihole_handle():
    """Connect to PiHole API and return handle."""
    # There should only be 1 entry (the "active" one).  Maybe get the last?
    credentials = PiHoleAdmin.objects.get(pk=1)

    url = f'http://{credentials.name}/'
    return PiHole6(url, credentials.passwd)


class query(object):
    pass


def convert_response(resp):
    """take JSON reply list from API and convert to our query model"""
    result = []
    for i in resp['queries']:
        obj = query()
        obj.start = datetime.datetime.fromtimestamp(i['time'])
        obj.querytype = i['type']
        obj.host = i['domain']
        obj.src = i['client']['ip']
        obj.ftl = i['status']
        result.append(obj)

    return result


def index(request):
    pihole = get_pihole_handle()
    queries = convert_response(pihole.get_queries(length=QUERYLEN))

    #queries = DnsQuery.objects.order_by('-start')
    ###
    paginator = Paginator(queries, PAGESIZE) # 25 items per page

    page = request.GET.get('page')
    try:
        latest_queries = paginator.page(page)
    except PageNotAnInteger:
        # If page is not an integer, deliver first page.
        latest_queries = paginator.page(1)
    except EmptyPage:
        # If page is out of range (e.g. 9999), deliver last page of results.
        latest_queries = paginator.page(paginator.num_pages)

    return render(request, 'dnspihole/index.html',
                  { 'latest_queries': latest_queries })


def by_ip(request, ip):
    pihole = get_pihole_handle()
    queries = convert_response(pihole.get_queries(client_ip=ip, 
                                                  length=QUERYLEN))

    #queries = DnsQuery.objects.filter(src__ip=ip).order_by('-start')
    paginator = Paginator(queries, PAGESIZE) # 25 items per page

    page = request.GET.get('page')
    try:
        latest_queries = paginator.page(page)
    except PageNotAnInteger:
        # If page is not an integer, deliver first page.
        latest_queries = paginator.page(1)
    except EmptyPage:
        # If page is out of range (e.g. 9999), deliver last page of results.
        latest_queries = paginator.page(paginator.num_pages)

    return render(request, 'dnspihole/index.html',
                  { 'latest_queries': latest_queries })


def by_query(request, host):
    pihole = get_pihole_handle()
    queries = convert_response(pihole.get_queries(domain=host,
                                                  length=QUERYLEN))

    #queries = DnsQuery.objects.filter(host=host).order_by('-start')
    paginator = Paginator(queries, PAGESIZE) # 25 items per page

    page = request.GET.get('page')
    try:
        latest_queries = paginator.page(page)
    except PageNotAnInteger:
        # If page is not an integer, deliver first page.
        latest_queries = paginator.page(1)
    except EmptyPage:
        # If page is out of range (e.g. 9999), deliver last page of results.
        latest_queries = paginator.page(paginator.num_pages)

    return render(request, 'dnspihole/index.html',
                  { 'latest_queries': latest_queries })


def ip_summary(request, ip):
    pihole = get_pihole_handle()
    queries = convert_response(pihole.get_queries(client_ip=ip,
                                                  length=QUERYLEN))

    # calc frequency distribution
    freq = {}
    for x in queries:
        if x.host in freq:
            freq[x.host] += 1
        else:
            freq[x.host] = 1
    counts = sorted(freq.items(), key=lambda item: item[1], reverse=True)
    # need src/host/count
    latest_queries = []
    for x in counts:
        obj = query()
        obj.src = ip
        # need to escape/protect host against 'http://' chars
        obj.host = urllib.parse.quote(x[0], safe="")
        obj.num_queries = x[1]
        latest_queries.append(obj)

    ###
    # latest_queries = DnsQuery.objects.filter(src__ip=ip).values(
    #     'src__ip', 'host').annotate(
    #         num_queries=Count('host')).order_by('-num_queries')
    #print("DBG: summary query = ", latest_queries.query)

    return render(request, 'dnspihole/summary.html',
                  { 'latest_queries': latest_queries })
