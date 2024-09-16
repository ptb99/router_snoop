#! /usr/bin/python3

###
### experiment with running tcpdump on OpenWRT router
###

import paramiko

server = '192.168.1.1'
username = 'root'
expr = '"tcp and tcp[tcpflags] & (tcp-syn|tcp-fin|tcp-rst) != 0"'
command = "tcpdump -n -tt -i br-lan -c 100 {0}".format(expr)
#command = 'ls -l /tmp' 
         

class TCPConn(object):
    def __init__(self, start, src, dst, end=0, srvlen=0, cltlen=0):
        self.start = float(start)
        self.src = src
        self.dst = dst
        self.end = float(end)
        self.srvlen = srvlen
        self.cltlen = cltlen


class TCPConnDB(object):
    def __init__(self):
        self.db = {}

    def add(self, t, src, dst, flags, seq):
        if 'S' in flags:
            s = self.search(src, dst)
            if s == 0:
                self.insert(t, src, dst)
            elif s == -1:
                x = self.db[dst,src]
                if float(t) < x.start:
                    print ('DBG: why is 2nd SYN before 1st?')
            else:
                print ('DBG: repeat of 1st SYN')
        else:
            # assert F or R in flags
            s = self.search(src, dst)
            if s == 0:
                #print ('DBG: ignore isolated FIN/RST')
                pass
            elif s == 1:
                x = self.db[src,dst]
                x.srvlen = seq
                if float(t) > x.end:
                    x.end = float(t)
            else:
                x = self.db[dst,src]
                x.cltlen = seq
                if float(t) > x.end:
                    x.end = float(t)

    def search(self, src, dst):
        if (src,dst) in self.db:
            return 1
        elif (dst,src) in self.db:
            return -1
        else:
            return 0

    def insert(self, t, src, dst):
        x = TCPConn(t, src, dst)
        self.db[src, dst] = x

    def purge(self, t):
        to_remove = []
        for key,x in self.db.items():
            #if x.end > 0 and (t - x.end) > 60:
            if x.end > 0:
                print(x.src, x.dst, x.start, 
                      (x.end - x.start), x.srvlen, x.cltlen)
                to_remove.append(key)
        for k in to_remove:
            del self.db[k]


db = TCPConnDB()

def process(line):
    fields = line.split()
    if fields[1] == 'IP' and fields[5] == 'Flags':
        t = fields[0]
        src = fields[2]
        dst = fields[4].rstrip(':')
        flags = fields[6].rstrip(',')
        seq = fields[8].rstrip(',')
        #print (t, src, dst, flags, seq)
        db.add(t, src, dst, flags, seq)
    else:
        print ('UNK:', line.rstrip())


ssh = paramiko.SSHClient()
ssh.load_system_host_keys()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

#Loads the user's local known host file.
#ssh.load_host_keys(os.path.expanduser(os.path.join("~", ".ssh", "known_hosts")))

#Connects to the local SSH agent and tries to obtain the private key
ssh.connect(server, username=username, allow_agent=True)

_, ss_stdout, ss_stderr = ssh.exec_command(command)
for l in ss_stdout:
    process(l)
for l in ss_stderr:
    print('ERR: ', l.rstrip())
ssh.close()
db.purge(0)


## Alternate code using a select loop
# channel = ssh.get_transport().open_session()
# channel.exec_command("tail -f /var/log/everything/current")
# while True:
#     if channel.exit_status_ready():
#         break
#     rl, wl, xl = select.select([channel], [], [], 0.0)
#     if len(rl) > 0:
#         print channel.recv(1024)

# stdin, stdout, stderr = ssh.exec_command(command)
# # TODO() : if an error is thrown, stop further rules and revert back changes
# # Wait for the command to terminate
# while not stdout.channel.exit_status_ready():
#     # Only print data if there is data to read in the channel
#     if stdout.channel.recv_ready():
#         rl, wl, xl = select.select([ stdout.channel ], [ ], [ ], 0.0)
#         if len(rl) > 0:
#             tmp = stdout.channel.recv(1024)
#             output = tmp.decode()
#             print output
