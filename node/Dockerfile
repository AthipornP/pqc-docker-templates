# Define build arguments for version tags, installation paths, and configurations
ARG UBUNTU_VERSION=24.04
ARG INSTALLDIR=/opt/oqssa

# OpenSSL/OQS Versions
ARG OPENSSL_TAG=openssl-3.4.0
ARG LIBOQS_TAG=0.13.0
ARG OQSPROVIDER_TAG=0.9.0

# Node.js specific versions
ARG NODEJS_VERSION=v22.16.0
ARG CARES_VERSION=1.28.0
ARG LIBUV_VERSION=v1.50.0

# Stage 1: Build - Compile and assemble all necessary components and dependencies
FROM ubuntu:${UBUNTU_VERSION} AS intermediate
LABEL version="1.0"

ARG OPENSSL_TAG
ARG LIBOQS_TAG
ARG OQSPROVIDER_TAG
ARG INSTALLDIR
ARG NODEJS_VERSION
ARG CARES_VERSION
ARG LIBUV_VERSION

ENV DEBIAN_FRONTEND=noninteractive
ENV OPENSSL3_DIR=${INSTALLDIR}

# Install required build tools and system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
            libtool automake autoconf cmake ninja-build ca-certificates \
            make openssl libssl-dev pkg-config git wget xz-utils \
            build-essential python3 \
            libnghttp2-dev libbrotli-dev zlib1g-dev \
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

# Build newer version of libuv
WORKDIR /opt
RUN git clone https://github.com/libuv/libuv.git && \
    cd libuv && \
    git checkout ${LIBUV_VERSION}

WORKDIR /opt/libuv
RUN sh autogen.sh && \
    ./configure \
          --prefix=${INSTALLDIR} \
          CFLAGS="-O3 -fPIC" && \
    make -j "$(nproc)" install

# Build newer version of c-ares
WORKDIR /opt/cares
RUN export cares_path=$(echo "$CARES_VERSION" | tr . _) && \
    wget https://github.com/c-ares/c-ares/releases/download/cares-${cares_path}/c-ares-${CARES_VERSION}.tar.gz && \
    tar -xzvf c-ares-${CARES_VERSION}.tar.gz >/dev/null && \
    cd c-ares-${CARES_VERSION} && \
    mkdir build && cd build && \
    cmake \
         -DCMAKE_INSTALL_PREFIX=${INSTALLDIR} \
         -DCMAKE_BUILD_TYPE=Release \
         -DCARES_STATIC=ON \
         -DCARES_SHARED=ON \
         -DCARES_INSTALL=ON \
         -DCMAKE_INSTALL_SO_NO_EXE=OFF \
         .. && \
    make -j "$(nproc)" install

# Download and build Node.js linked with PQC OpenSSL
WORKDIR /opt
RUN git clone https://github.com/nodejs/node.git && \
    cd node && \
    git checkout ${NODEJS_VERSION} && \
    openssl_libdir='lib64' && if [ "$(uname -m)" = "aarch64" ]; then openssl_libdir='lib'; fi && \
    export LDFLAGS="-L${INSTALLDIR}/${openssl_libdir} -lssl -lcrypto -Wl,-rpath,${INSTALLDIR}/${openssl_libdir} \
                    -L${INSTALLDIR}/lib64 -lcares -Wl,-rpath,${INSTALLDIR}/lib64 \
                    -L${INSTALLDIR}/lib -luv -Wl,-rpath,${INSTALLDIR}/lib" && \
    export CPPFLAGS="-I${INSTALLDIR}/include -fno-omit-frame-pointer" && \
    ./configure \
            --prefix=${INSTALLDIR} \
            --verbose \
            --shared-libuv \
            --shared-nghttp2 \
            --shared-openssl \
            --shared-zlib \
            --shared-cares \
            --shared-brotli \
            --openssl-conf-name openssl_conf && \
    make -j "$(nproc)" install

# Stage 2: Final Clean Image
FROM ubuntu:${UBUNTU_VERSION}

ARG INSTALLDIR

# Copy the compiled directory from intermediate stage
COPY --from=intermediate ${INSTALLDIR} ${INSTALLDIR}

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    libbrotli1 libnghttp2-14 ca-certificates \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Set PATH and Library path
ENV PATH="${INSTALLDIR}/bin:${PATH}"
ENV LD_LIBRARY_PATH="${INSTALLDIR}/lib64:${INSTALLDIR}/lib"

WORKDIR /app

# Configure OpenSSL to enforce PQC only after template initialization
RUN sed -i "s/providers = provider_sect/providers = provider_sect\nssl_conf = ssl_sect\n\n\[ssl_sect\]\nsystem_default = system_default_sect\n\n\[system_default_sect\]\nGroups = mlkem768:p384_mlkem768\n/g" /opt/oqssa/ssl/openssl.cnf

CMD ["node", "-v"]
