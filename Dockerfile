FROM python:3.10-alpine

ENV MODEL=gpt-4o-mini

COPY . /var/ia

WORKDIR /var/ia

RUN pip install -r /var/ia/requirements.txt

ENTRYPOINT [ "python", "-m" ]