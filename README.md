# Readable whitelist subscription

A presentation-only mirror of the public Igareck white-CIDR subscription. It preserves all connection bytes before each URI fragment; the upstream source is automatically fetched and labels are replaced with readable country/region labels. The upstream author's country and network labels are not independently verified. An unknown region is not guessed.

The subscription consists entirely of publicly shared third-party endpoints; their availability, safety, and privacy are not guaranteed. It does not contain the owner's private VPN credentials.

Original collection: https://github.com/igareck/vpn-configs-for-russia

Updates run hourly through GitHub Actions, subject to GitHub scheduling. If the source is invalid or an unknown URI scheme appears, the job fails and leaves the last published subscription intact. Clients must independently refresh the subscription and the subscription URL must be reachable from their network.
