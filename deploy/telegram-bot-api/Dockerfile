FROM debian:trixie-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates git clang g++ cmake make gperf libssl-dev zlib1g-dev
# Official Telegram Bot API 10.5, including its pinned TDLib submodule.
WORKDIR /src
RUN git init && git remote add origin https://github.com/tdlib/telegram-bot-api.git \
    && git fetch --depth=1 origin 5df614c91dab8662cfbb24a501ec89949fdcfebb \
    && git checkout --detach FETCH_HEAD && git submodule update --init --recursive --depth=1
RUN CC=clang CXX=clang++ cmake -S . -B build -DCMAKE_BUILD_TYPE=Release \
    && cmake --build build --target telegram-bot-api --parallel 1 \
    && strip build/telegram-bot-api

FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates libssl3t64 libstdc++6 zlib1g \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 10002 --home-dir /var/lib/telegram-bot-api --create-home botapi \
    && install -d -o botapi -g botapi -m 0700 /var/lib/telegram-bot-api/tmp
COPY --from=build /src/build/telegram-bot-api /usr/local/bin/
USER botapi
WORKDIR /var/lib/telegram-bot-api
RUN telegram-bot-api --version
ENTRYPOINT ["telegram-bot-api","--local","--http-port=8081","--dir=/var/lib/telegram-bot-api","--temp-dir=/var/lib/telegram-bot-api/tmp"]
