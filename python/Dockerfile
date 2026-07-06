# Define build arguments for version tags, installation paths, and configurations
ARG UBUNTU_VERSION=24.04
ARG INSTALLDIR=/opt/oqssa

# OpenSSL/OQS Versions
ARG OPENSSL_TAG=openssl-3.4.0
ARG LIBOQS_TAG=0.13.0
ARG OQSPROVIDER_TAG=0.9.0

# Python specific versions (Use Python 3.12.x)
ARG PYTHON_VERSION=3.12.3

# Stage 1: Build - Compile and assemble all necessary components and dependencies
FROM ubuntu:${UBUNTU_VERSION} AS intermediate
LABEL version="1.0"

ARG OPENSSL_TAG
ARG LIBOQS_TAG
ARG OQSPROVIDER_TAG
ARG INSTALLDIR
ARG PYTHON_VERSION

ENV DEBIAN_FRONTEND=noninteractive
ENV OPENSSL3_DIR=${INSTALLDIR}

# Install required build tools and system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
            libtool automake autoconf cmake ninja-build ca-certificates \
            make openssl libssl-dev pkg-config git wget xz-utils \
            build-essential libffi-dev libgdbm-dev libsqlite3-dev \
            zlib1g-dev libbz2-dev libreadline-dev liblzma-dev uuid-dev \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Download and prepare source files needed for the build process
WORKDIR /opt
RUN git clone --depth 1 --branch ${LIBOQS_TAG} https://github.com/open-quantum-safe/liboqs && \
    git clone --depth 1 --branch ${OPENSSL_TAG} https://github.com/openssl/openssl.git && \
    git clone --depth 1 --branch ${OQSPROVIDER_TAG} https://github.com/open-quantum-safe/oqs-provider.git

# Build and install liboqs
WORKDIR /opt/liboqs/build
RUN cmake -G"Ninja" ..  \
    -DCMAKE_INSTALL_PREFIX=${INSTALLDIR} && ninja install

# Build and install OpenSSL
WORKDIR /opt/openssl
RUN openssl_libdir='lib64' && if [ "$(uname -m)" = "aarch64" ]; then openssl_libdir='lib'; fi && \
    LDFLAGS="-Wl,-rpath -Wl,${INSTALLDIR}/$openssl_libdir" ./config shared --prefix=${INSTALLDIR} && \
    make -j"$(nproc)" && make install_sw install_ssldirs;

# Set PATH to include the new OpenSSL binaries
ENV PATH="${INSTALLDIR}/bin:${PATH}"

# Build, install, and configure the oqs-provider for OpenSSL integration
WORKDIR /opt/oqs-provider
RUN ln -s ../openssl . && \
    openssl_libdir='lib64' && if [ "$(uname -m)" = "aarch64" ]; then openssl_libdir='lib'; fi && \
    cmake -DOPENSSL_ROOT_DIR=${INSTALLDIR} -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH=${INSTALLDIR} -S . -B _build && \
    cmake --build _build  && cp _build/lib/oqsprovider.so ${INSTALLDIR}/$openssl_libdir/ossl-modules && \
    sed -i "s/default = default_sect/default = default_sect\noqsprovider = oqsprovider_sect/g" ${INSTALLDIR}/ssl/openssl.cnf && \
    sed -i "s/\[default_sect\]/\[default_sect\]\nactivate = 1\n\[oqsprovider_sect\]\nactivate = 1\n/g" ${INSTALLDIR}/ssl/openssl.cnf

# Download, compile, and build Python linked with PQC OpenSSL
WORKDIR /opt
RUN wget https://www.python.org/ftp/python/${PYTHON_VERSION}/Python-${PYTHON_VERSION}.tar.xz && \
    tar -xf Python-${PYTHON_VERSION}.tar.xz && \
    rm Python-${PYTHON_VERSION}.tar.xz

WORKDIR /opt/Python-${PYTHON_VERSION}
RUN openssl_libdir='lib64' && if [ "$(uname -m)" = "aarch64" ]; then openssl_libdir='lib'; fi && \
    export LD_LIBRARY_PATH="${INSTALLDIR}/${openssl_libdir}:${LD_LIBRARY_PATH}" && \
    export LDFLAGS="-L${INSTALLDIR}/${openssl_libdir} -Wl,-rpath,${INSTALLDIR}/${openssl_libdir}" && \
    export CPPFLAGS="-I${INSTALLDIR}/include" && \
    ./configure \
        --prefix=${INSTALLDIR} \
        --with-openssl=${INSTALLDIR} \
        --with-openssl-rpath=auto \
        --enable-optimizations && \
    make -j "$(nproc)" && \
    make install

# Stage 2: Final Clean Image - Copy compiled binary to clean Ubuntu image
FROM ubuntu:${UBUNTU_VERSION}

ARG INSTALLDIR

# Copy the compiled OpenSSL + PQC + Python directory from Intermediate stage
COPY --from=intermediate ${INSTALLDIR} ${INSTALLDIR}

# Install runtime dependencies required for Python and basic libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates libsqlite3-0 libffi8 liblzma5 libbz2-1.0 \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Set Environment variables
ENV PATH="${INSTALLDIR}/bin:${PATH}"
ENV LD_LIBRARY_PATH="${INSTALLDIR}/lib64:${INSTALLDIR}/lib"

# Upgrade pip using newly built Python
RUN python3 -m pip install --no-cache-dir -U pip

WORKDIR /app

# Configure OpenSSL to enforce PQC only after pip upgrades and application setup
RUN sed -i "s/providers = provider_sect/providers = provider_sect\nssl_conf = ssl_sect\n\n\[ssl_sect\]\nsystem_default = system_default_sect\n\n\[system_default_sect\]\nGroups = mlkem768:p384_mlkem768\n/g" /opt/oqssa/ssl/openssl.cnf

CMD ["python3", "-c", "import ssl; print('Python SSL OpenSSL version:', ssl.OPENSSL_VERSION)"]
