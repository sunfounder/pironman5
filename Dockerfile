FROM ubuntu:24.04

ARG VARIANT=base
ARG PIPOWER5=false
ARG PIPOWER5_BRANCH=
ARG PM_AUTO_BRANCH=

RUN apt-get update && apt-get install -y curl sudo util-linux git

# Ensure HOME and USER are set for the installer framework
RUN mkdir -p /root
ENV USER=root
ENV HOME=/root

# Copy files that install.sh references at ${HOME}/pironman5/
RUN mkdir -p /root/pironman5/bin /root/pironman5/overlays /root/pironman5/scripts
COPY install.sh /tmp/install.sh
COPY bin/ /root/pironman5/bin/
COPY overlays/ /root/pironman5/overlays/
COPY scripts/ /root/pironman5/scripts/

RUN EXTRA_ARGS=""; \
    if [ "$PIPOWER5" = "true" ]; then EXTRA_ARGS="--pipower5"; fi; \
    if [ -n "$PIPOWER5_BRANCH" ]; then EXTRA_ARGS="$EXTRA_ARGS --pipower5-branch $PIPOWER5_BRANCH"; fi; \
    if [ -n "$PM_AUTO_BRANCH" ]; then EXTRA_ARGS="$EXTRA_ARGS --pm-auto-branch $PM_AUTO_BRANCH"; fi; \
    bash /tmp/install.sh --variant "$VARIANT" --container $EXTRA_ARGS

RUN rm -rf /tmp/install.sh

COPY docker-entrypoint.sh /
RUN chmod +x /docker-entrypoint.sh

EXPOSE 34001
CMD ["/docker-entrypoint.sh"]