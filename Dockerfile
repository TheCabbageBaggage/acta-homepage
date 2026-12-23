FROM python:3-alpine
COPY *.html sitemap.xml robots.txt llms.txt /www/
COPY en /www/en
COPY oma /www/oma
COPY gym /www/gym
COPY kraftkost /www/kraftkost
COPY clipper /www/clipper
COPY lotse /www/lotse
COPY assets /www/assets
# Auch mit großem Anfangsbuchstaben erreichbar, z. B. actasystems.eu/Clipper
RUN for p in Oma:oma Gym:gym Kraftkost:kraftkost Clipper:clipper Lotse:lotse; do \
      ln -s "${p#*:}" "/www/${p%%:*}" && ln -s "${p#*:}" "/www/en/${p%%:*}"; done
WORKDIR /www
CMD ["python3", "-m", "http.server", "8080"]
