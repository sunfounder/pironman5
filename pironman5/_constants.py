import os
import sys


def _detect_app_name():
    """Resolve the install identity (pironman5 / pipower5).

    Priority: SF_APP_NAME env (systemd unit sets it) -> the name this CLI was
    invoked as -> the /opt/<app>/ layout the interpreter lives in.
    """
    env_name = os.environ.get('SF_APP_NAME')
    if env_name:
        return env_name
    argv0 = sys.argv[0] or ''
    if os.path.basename(argv0) == 'pipower5':
        return 'pipower5'
    real = os.path.realpath(argv0)
    for app in ('pipower5', 'pironman5'):
        if '/opt/%s/' % app in real:
            return app
    return 'pironman5'


# Single knob: APP_NAME selects the install identity (pironman5 / pipower5).
# Directory, log dir, service name, binary name and system user all derive from it.
APP_NAME = _detect_app_name()
APP_HOME = os.environ.get('SF_APP_HOME') or ('/opt/' + APP_NAME)
LOG_DIR = os.environ.get('SF_LOG_DIR') or ('/var/log/' + APP_NAME)
APP_USER = os.environ.get('SF_APP_USER') or APP_NAME
SERVICE_NAME = APP_NAME + '.service'
VENV_DIR = os.path.join(APP_HOME, 'venv')

DEFAULT_DEBUG_LEVEL = 'INFO' # 'DEBUG' | 'INFO' | 'WARNING' | 'ERROR' | 'CRITICAL'

CONFIG_PATH = os.path.join(APP_HOME, 'config.json')
