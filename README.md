# Pironman 5

Pironman 5 case

Quick Links:

- [Pironman 5](#pironman-5)
  - [About Pironman5](#about-pironman5)
  - [Links](#links)
  - [Installation](#installation)
  - [Update](#update)
  - [Troubleshooting](#troubleshooting)
  - [Compatible Systems](#compatible-systems)
    - [Ubuntu 24.04 server eth0 and wifi not work](#ubuntu-2404-server-eth0-and-wifi-not-work)
    - [Debug](#debug)
  - [About SunFounder](#about-sunfounder)
  - [Contact us](#contact-us)

## About Pironman5

## Links

- SunFounder Online Store &emsp; <https://www.sunfounder.com/>
- Documentation &emsp; <https://docs.sunfounder.com/projects/pironman5/en/latest/>

## Installation

```bash
curl -sSL "https://raw.githubusercontent.com/sunfounder/pironman5/v1/install.sh" | sudo bash
```

To install PiPower5 as a plugin alongside Pironman 5, append `--pipower5`:

```bash
curl -sSL "https://raw.githubusercontent.com/sunfounder/pironman5/v1/install.sh" | sudo bash -s -- --pipower5
```

To install without the web dashboard (pm_dashboard is not installed), append `--no-dashboard`:

```bash
curl -sSL "https://raw.githubusercontent.com/sunfounder/pironman5/v1/install.sh" | sudo bash -s -- --no-dashboard
```

The monitoring, OLED, fan and PiPower 5 functions keep working; the service logs
`PM Dashboard not found skipping` and there is no web page on port 34001.
The choice is remembered in `/opt/<app>/.no_dashboard` and later installs and
`pironman5 update` skip the dashboard too; delete that file to install it again.
(`pironman5 -rd` also writes the marker when it removes the dashboard.)

> **For users in mainland China (Gitee mirror):** append `--cn` to download the installer and all resources from Gitee instead of GitHub:
>
> ```bash
> curl -sSL "https://gitee.com/sunfounder/pironman5/raw/v1/install.sh" | sudo bash -s -- --cn
> ```
>
> With PiPower5 plugin:
>
> ```bash
> curl -sSL "https://gitee.com/sunfounder/pironman5/raw/v1/install.sh" | sudo bash -s -- --cn --pipower5
> ```

> If your system does not support piping directly into `bash`, download the script first and then run it:
>
> ```bash
> curl -sSL "https://raw.githubusercontent.com/sunfounder/pironman5/v1/install.sh" -o install.sh
> sudo bash install.sh
> ```
>
> With PiPower5 plugin:
>
> ```bash
> curl -sSL "https://raw.githubusercontent.com/sunfounder/pironman5/v1/install.sh" -o install.sh
> sudo bash install.sh --pipower5
> ```

> **For Pro Max:** The Pro Max includes a 4.3" touchscreen and can auto-launch the dashboard on boot. We recommend switching the touchscreen mode from the default **Mouse Emulation** to **Multitouch** — this enables phone/tablet-like touch gestures and makes the dashboard much easier to use.
>
> 1. **Raspberry Pi Icon** >> **Preferences** >> **Control Centre**
> 2. Select **Screen** tab
> 3. Long press / right click on **DSI-2**
> 4. Select **Touchscreen** >> **Mode** >> **Multitouch**

## Update

<https://github.com/sunfounder/pironman5/blob/main/CHANGELOG.md>

## Troubleshooting

If InfluxDB (history / dashboard data logging) stops working after an update, run the built-in doctor:

```bash
sudo pironman5 doctor          # report only
sudo pironman5 doctor --fix    # report and repair
```

It checks and repairs the problems that are usually left behind by upgrading an old 1.2.x installation:

- duplicate TOML keys in `/etc/influxdb/influxdb.conf` - `influxd` refuses to start with `Key 'http.log-enabled' has already been defined`
- `/var/lib/influxdb` not owned by the `influxdb` user - `influxdb.service` dies with `permission denied`
- `influxdb.service` / `pironman5.service` not enabled or not running
- `/opt/pironman5` and `/var/log/pironman5` ownership

Re-running the installer performs the same repair:

```bash
curl -sSL "https://raw.githubusercontent.com/sunfounder/pironman5/v1/install.sh" | sudo bash
```

Upgrading an old 1.2.x installation also leaves its history behind: 1.2.x stored it in the InfluxDB database `pironman5`, while this version uses one database per product (`pironman5-max`, `pironman5-mini`, ...). Copy it over with:

```bash
sudo pironman5 migrate-history            # report what can be copied
sudo pironman5 migrate-history --yes      # copy it
```

It copies only the points inside the configured retention window and older than the oldest point already in the target database (so newer data is never overwritten), never deletes anything, and runs automatically at the end of the installation (`--skip-history-migration` opts out).

## Compatible Systems

Operate Systems that passed the test on the Raspberry Pi 5:

Operate System | Release Date | Compatible
:---   | :---: | :---: 
Raspberry Pi OS Desktop - bookworm (64 bit) | 2024-11-19 | &#x2705;
Raspberry Pi OS Desktop - bookworm (32 bit) | 2024-11-19 |  &#x2705;
Raspberry Pi OS Full - bookworm (64 bit) | 2024-11-19 |  &#x2705;
Raspberry Pi OS Full - bookworm (32 bit) | 2024-11-19 |  &#x2705;
Raspberry Pi OS lite - bookworm (64 bit) | 2024-11-19 |  &#x2705;
Raspberry Pi OS lite - bookworm (64 bit) | 2024-11-19 |  &#x2705;
Ubuntu Desktop 24.04.1 LTS (64 bit) | 2024-08-29 |  &#x2705;
Ubuntu Server 24.04.1 LTS (64 bit) | 2024-10-10 |  &#x2705;
Ubuntu Desktop 24.10 (64 bit) | 2024-10-10 |   &#x2705;
Ubuntu Server 24.10 (64 bit) | 2024-08-29 |   &#x2705;
Kali Linux | 2024-08-27 | &#x2705;
Home Assistant OS 14.0 | 2024-12-03 | &#x2705;
Homebridge bookworm (64 bit) | 2024-05-03 | &#x2705;
Homebridge bookworm (64 bit) | 2024-05-03 | &#x2705;
Batocera Linux | 2024-07-31 | &#x2705;
Debian Trixie (64 bit) | 2026-09-14 | &#x2705;

### Ubuntu 24.04 server eth0 and wifi not work

https://www.reddit.com/r/Ubuntu/comments/1d0s8v5/ubuntu_2404_server_on_my_raspberry_pi_5_and_eth0/


### Debug

Clone the dependency you want to debug or edit

```bash
git clone https://github.com/sunfounder/pironman5.git
git clone https://github.com/sunfounder/pm_dashboard.git
git clone https://github.com/sunfounder/pm_auto.git
git clone https://github.com/sunfounder/sf_rpi_status.git
```

Make adjustments, and manually install the package

```bash
# install from folder
sudo /opt/pironman5/venv/bin/pip3 uninstall pironman5 -y && sudo /opt/pironman5/venv/bin/pip3 install ~/pironman5 --no-build-isolation && sudo chown -R pironman5:pironman5 /opt/pironman5
sudo /opt/pironman5/venv/bin/pip3 uninstall pm_dashboard -y && sudo /opt/pironman5/venv/bin/pip3 install ~/pm_dashboard --no-build-isolation && sudo chown -R pironman5:pironman5 /opt/pironman5
sudo /opt/pironman5/venv/bin/pip3 uninstall pm_auto -y && sudo /opt/pironman5/venv/bin/pip3 install ~/pm_auto --no-build-isolation && sudo chown -R pironman5:pironman5 /opt/pironman5
sudo /opt/pironman5/venv/bin/pip3 uninstall sf_rpi_status -y && sudo /opt/pironman5/venv/bin/pip3 install ~/sf_rpi_status --no-build-isolation && sudo chown -R pironman5:pironman5 /opt/pironman5
sudo /opt/pironman5/venv/bin/pip3 uninstall pipower5 -y && sudo /opt/pironman5/venv/bin/pip3 install ~/pipower5 --no-build-isolation && sudo chown -R pironman5:pironman5 /opt/pironman5

# install from github repo
sudo /opt/pironman5/venv/bin/pip3 uninstall sf_rpi_status -y && sudo /opt/pironman5/venv/bin/pip3 install git+https://github.com/sunfounder/sf_rpi_status.git --no-build-isolation && sudo chown -R pironman5:pironman5 /opt/pironman5
sudo /opt/pironman5/venv/bin/pip3 uninstall pipower5 -y && sudo /opt/pironman5/venv/bin/pip3 install git+https://github.com/sunfounder/pipower5.git --no-build-isolation && sudo chown -R pironman5:pironman5 /opt/pironman5
sudo /opt/pironman5/venv/bin/pip3 uninstall pm_auto -y && sudo /opt/pironman5/venv/bin/pip3 install git+https://github.com/sunfounder/pm_auto.git@1.4.x --no-build-isolation && sudo chown -R pironman5:pironman5 /opt/pironman5
sudo /opt/pironman5/venv/bin/pip3 uninstall pm_dashboard -y && sudo /opt/pironman5/venv/bin/pip3 install git+https://github.com/sunfounder/pm_dashboard.git@1.3.x --no-build-isolation && sudo chown -R pironman5:pironman5 /opt/pironman5
```


Start/stop the service for debug

```bash
sudo systemctl stop pironman5.service
sudo systemctl start pironman5.service
sudo systemctl restart pironman5.service
sudo -u pironman5 /opt/pironman5/venv/bin/python3

journalctl -xefu pironman5.service
sudo systemctl restart pironman5.service && journalctl -xefu pironman5.service
```

## About SunFounder

SunFounder is a company focused on STEAM education with products like open source robots, development boards, STEAM kit, modules, tools and other smart devices distributed globally. In SunFounder, we strive to help elementary and middle school students as well as hobbyists, through STEAM education, strengthen their hands-on practices and problem-solving abilities. In this way, we hope to disseminate knowledge and provide skill training in a full-of-joy way, thus fostering your interest in programming and making, and exposing you to a fascinating world of science and engineering. To embrace the future of artificial intelligence, it is urgent and meaningful to learn abundant STEAM knowledge.

## Contact us

website:
    www.sunfounder.com

E-mail:
    service@sunfounder.com

## Install fixes (ultra test branch)

- The PiPower 5 driver is now installed from the prebuilt module and overlay for
  the running kernel (pipower5 release assets, `scripts/install_pipower5_driver.sh`)
  when one exists; only otherwise does it build from source. This also covers
  Raspberry Pi OS Bookworm 32-bit on a Pi 5, where the 64-bit kernel headers
  cannot be installed (`linux-headers-...:arm64` needs `gcc-12:arm64` on an armhf
  userland). The source fallback adds the arm64 architecture, runs `apt-get update`
  and retries the header install.
- Newer sudo (1.9.17p2-6 and later) no longer keeps `/usr/local/bin` in
  `secure_path`, so `sudo pironman5` / `sudo pipower5` returned command not found.
  The installer now also links both CLIs into `/usr/bin`, the CLI calls sudo with
  its absolute path, and uninstall removes both symlinks.
- `--pm-auto-branch <branch>` overrides the pm_auto branch (default `v2`), for
  testing a fix branch without merging it.
