ARG registry
FROM $registry/labtainer.base2

RUN apt-get update && \
    DEBIAN_FRONTEND=noninteractive apt-get install -y \
        python3 \
        python3-pip \
        sox \
        nano \
        vim \
        sudo && \
    rm -rf /var/lib/apt/lists/*

RUN pip3 install --no-cache-dir numpy

RUN id -u ubuntu >/dev/null 2>&1 || useradd -ms /bin/bash ubuntu
RUN usermod -aG sudo ubuntu && echo 'ubuntu ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/ubuntu && chmod 440 /etc/sudoers.d/ubuntu

RUN mkdir -p /home/ubuntu/.local/bin \
    /home/ubuntu/.local/result \
    /home/ubuntu/.config \
    /home/ubuntu/inbox \
    /lab

COPY _bin/ /lab/

RUN chmod +x \
    /lab/recv_from_client.py \
    /lab/extract_auth.py \
    /lab/verify_auth.py \
    /lab/run_extract.sh \
    /lab/run_verify.sh && \
    cp /lab/recv_from_client.py /home/ubuntu/.local/bin/recv_from_client.py && \
    cp /lab/extract_auth.py /home/ubuntu/.local/bin/extract_auth.py && \
    cp /lab/verify_auth.py /home/ubuntu/.local/bin/verify_auth.py && \
    cp /lab/run_extract.sh /home/ubuntu/.local/bin/run_extract.sh && \
    cp /lab/run_verify.sh /home/ubuntu/.local/bin/run_verify.sh && \
    cp /lab/key.txt /home/ubuntu/key.txt && \
    chown -R root:root /lab && \
    chown -R ubuntu:ubuntu /home/ubuntu

WORKDIR /home/ubuntu
ENV HOME=/home/ubuntu
USER ubuntu

CMD ["/bin/bash", "-lc", "mkdir -p /home/ubuntu/.local/result /home/ubuntu/inbox && python3 /home/ubuntu/.local/bin/recv_from_client.py --host 0.0.0.0 --port 5003 --dest /home/ubuntu/inbox > /home/ubuntu/.local/result/recv.log 2>&1 & exec /bin/bash"]
