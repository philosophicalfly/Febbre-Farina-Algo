# Read by the other scripts: the settings, and how they reach the VPS.
[ -f settings.env ] || { echo "copy settings.env.example to settings.env and fill it in" >&2; exit 2; }
. ./settings.env
[ -n "$DOMAIN" ] && [ -n "$SSH" ] || { echo "settings.env needs DOMAIN and SSH" >&2; exit 2; }

vps() { ssh -o ServerAliveInterval=20 $SSH "$@"; } # SSH may hold options too
