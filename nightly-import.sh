#! /bin/sh

###
### Designed to run from cron, taking yesterday's log file and importing the DHCP records
###

grep DHCPACK /var/log/syslog.1 | \
	docker run -i --rm --mount type=volume,src=snoop_db,dst=/opt/db router_snoop importdhcp
