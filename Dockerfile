FROM python:3.7-slim-buster

LABEL maintainer="smoujami@dukketta.com"

RUN echo 'APT::Install-Recommends 0;' >> /etc/apt/apt.conf.d/01norecommends \
    && echo 'APT::Install-Suggests 0;' >> /etc/apt/apt.conf.d/01norecommends \
    && DEBIAN_FRONTEND=noninteractive \
    && apt-get update \
    && apt-get install -y build-essential --no-install-recommends \
    && pip install --no-cache-dir gevent gunicorn pipenv \
    && apt-get remove -y build-essential \
    && apt-get autoremove -y \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONUNBUFFERED=1 ENVIRONMENT=pre APP_HOME=/microservice/
ENV CONFIGMAP_FILE="$APP_HOME"config-docker.yml
RUN mkdir $APP_HOME

WORKDIR $APP_HOME
COPY Pipfile* /tmp/
RUN cd /tmp && pipenv lock --requirements > requirements.txt
RUN pip install -r /tmp/requirements.txt
ADD . $APP_HOME

EXPOSE 8080

CMD ["gunicorn", "-c", "gunicorn.conf", "manage:app"]