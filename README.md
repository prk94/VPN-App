# VPN - Safe and Secure website

The public website for "VPN - Safe and Secure", a WireGuard VPN client for Android:

- `index.html`: what the app is and how it works
- `privacy.html`: privacy policy
- `terms.html`: terms and conditions
- `support.html`: common questions and how to report a problem

Plain HTML and CSS, with no JavaScript, no cookies and no third-party requests. The display font
(Bricolage Grotesque, SIL Open Font License, see `assets/fonts/OFL.txt`) is served from this
repository. The pages are written by `python3 build.py`; edit the text there, run it, and commit
the result. The site is made to be served by GitHub Pages from the root of the `main` branch.

To report a problem with the app, open an issue here. Never post a configuration file or a
private key: this repository is public.

"WireGuard" is a registered trademark of Jason A. Donenfeld. "VPN - Safe and Secure" is an independent app and
is not affiliated with or endorsed by the WireGuard project.
