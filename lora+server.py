import subprocess, os

def run(cmd):
    subprocess.run(cmd, shell=True, check=True)

# 1. Install Reticulum
run("pip install rns")

# 2. Generate default config + identity
run("rnsd & sleep 2 && kill $!")

# 3. Write your preferred config
config = """\
discovery_scope = global
[interfaces]
  [[RNode LoRa]]
  type = RNodeInterface
  enabled = yes
  port = /dev/ttyACM0
  frequency = 915000000
  bandwidth = 250000
  txpower = 17
  spreadingfactor = 9
  codingrate = 5
  mode = gateway
  interface_mode = 2 
[interfaces]
[[TCP Server Interface]]
type = TCPServerInterface
enabled = yes
listen_ip = 0.0.0.0
listen_port = 4242
mode = gateway
"""
os.makedirs(os.path.expanduser("~/.reticulum"), exist_ok=True)
with open(os.path.expanduser("~/.reticulum/config"), "w") as f:
    f.write(config)

# 4. Set up systemd service
service = f"""\
[Unit]
Description=Reticulum Daemon
After=network.target
[Service]
Type=simple
Restart=always
User={os.environ['USER']}
ExecStart=rnsd --service
[Install]
WantedBy=multi-user.target
"""
with open("/tmp/rnsd.service", "w") as f:
    f.write(service)
run("sudo mv /tmp/rnsd.service /etc/systemd/system/")
run("sudo systemctl daemon-reload && sudo systemctl enable --now rnsd")

