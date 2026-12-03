"""Pironman 5 command surface: web service, chassis controls and settings.

The pipower5 CLI imports this module, so a PiPower 5 install that also runs the
Pironman 5 web service is still driven with one command:

    pipower5 start
    pipower5 variant ups
    pipower5 plugin install pipower5

Nothing is duplicated and no process is spawned: the call lands in the
pironman5 implementation inside the same process. Keeping sys.argv[0] means a
PiPower 5 install stays branded pipower5 (config path, service name, log dir).
"""

import sys

COMMANDS = ("start", "stop", "launch-browser", "update", "uninstall",
            "variant", "plugin", "doctor", "migrate-history")


def run(command, argv):
    """Run one Pironman 5 command in this process; returns an exit code."""
    from ._cli import main as pironman5_main

    saved = list(sys.argv)
    sys.argv = [(saved[0] if saved else "pipower5"), command] + list(argv)
    try:
        result = pironman5_main()
    finally:
        sys.argv = saved
    return 0 if result is None else result
