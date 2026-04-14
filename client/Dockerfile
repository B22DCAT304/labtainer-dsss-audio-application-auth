ARG registry
FROM $registry/labtainer.base2

RUN apt-get update && \
    DEBIAN_FRONTEND=noninteractive apt-get install -y \
        python3 \
        python3-pip \
        sox \
        nano \
        vim \
        file \
        sudo && \
    rm -rf /var/lib/apt/lists/*

RUN pip3 install --no-cache-dir numpy

RUN id -u ubuntu >/dev/null 2>&1 || useradd -ms /bin/bash ubuntu
RUN usermod -aG sudo ubuntu && echo 'ubuntu ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/ubuntu && chmod 440 /etc/sudoers.d/ubuntu

RUN mkdir -p /home/ubuntu/.local/bin \
    /home/ubuntu/.local/result \
    /home/ubuntu/.config \
    /lab

COPY _bin/ /lab/

RUN chmod +x \
    /lab/make_cover.py \
    /lab/embed_auth.py \
    /lab/send_to_server.py \
    /lab/run_make_cover.sh \
    /lab/run_embed.sh \
    /lab/run_send.sh && \
    cp /lab/make_cover.py /home/ubuntu/.local/bin/make_cover.py && \
    cp /lab/embed_auth.py /home/ubuntu/.local/bin/embed_auth.py && \
    cp /lab/send_to_server.py /home/ubuntu/.local/bin/send_to_server.py && \
    cp /lab/run_make_cover.sh /home/ubuntu/.local/bin/run_make_cover.sh && \
    cp /lab/run_embed.sh /home/ubuntu/.local/bin/run_embed.sh && \
    cp /lab/run_send.sh /home/ubuntu/.local/bin/run_send.sh && \
    cp /lab/key.txt /home/ubuntu/key.txt && \
    cp /lab/auth.txt /home/ubuntu/auth.txt && \
    chown -R root:root /lab && \
    chown -R ubuntu:ubuntu /home/ubuntu

WORKDIR /home/ubuntu
ENV HOME=/home/ubuntu
USER ubuntu

CMD ["/bin/bash"]
