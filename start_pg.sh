#!/bin/bash
sudo mkdir -p /var/run/postgresql
sudo chown postgres:postgres /var/run/postgresql
sudo chmod 2775 /var/run/postgresql
sudo -u postgres /usr/lib/postgresql/17/bin/pg_ctl \
  -D /var/lib/postgresql/17/main \
  -o "-c config_file=/etc/postgresql/17/main/postgresql.conf" \
  -l /var/lib/postgresql/17/main/startup.log \
  start