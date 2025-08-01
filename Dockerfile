from python:3.10

COPY . /var/ia

WORKDIR /var/ia

RUN pip install -r /var/ia/requirements.txt