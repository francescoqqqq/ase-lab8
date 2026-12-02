#!/bin/sh
# Creates every secret of the application in secrets/ (never committed).
# Run from the root of the repository:  sh scripts/make-secrets.sh
# Runs on the laptop and on the CI runner. It overwrites the old secrets.
set -eu

SERVICES="gateway calc string history db"
OUT=secrets

mkdir -p "$OUT"
umask 077

# 1. One self-signed certificate + private key per service
for s in $SERVICES; do
  openssl req -x509 -newkey rsa:2048 -nodes -days 365 \
    -keyout "$OUT/$s.key" -out "$OUT/$s.crt" -subj "/CN=$s" \
    -addext "subjectAltName=DNS:$s,DNS:localhost,IP:127.0.0.1" 2>/dev/null
done

# 2. The bundle: all the certificates we trust (no keys!)
cat "$OUT"/*.crt > "$OUT/ca-bundle.pem"

# 3. Redis password and Fernet key
openssl rand -hex 24 > "$OUT/redis_password"
openssl rand -base64 32 | tr '+/' '-_' > "$OUT/data_key"

# 4. Certificates and bundle are public; keys and passwords stay private
chmod 644 "$OUT"/*.crt "$OUT/ca-bundle.pem"
chmod 600 "$OUT"/*.key "$OUT/redis_password" "$OUT/data_key"

echo "secrets: $(grep -c BEGIN "$OUT/ca-bundle.pem") certificates in the bundle"