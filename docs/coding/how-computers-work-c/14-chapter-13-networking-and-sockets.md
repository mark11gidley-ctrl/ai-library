# Chapter 13. Networking and Sockets


A network connection, seen from a C program, is one more file descriptor. You write bytes into it on one machine and read them out on another. Between those two calls sits a stack of protocols that splits your data into packets, routes them across the world, recovers from losses and reassembles them in order. This chapter explains that stack just enough to use it well, then builds a working client and server with the **sockets** API that every operating system provides.

## 13.1 Layers

Networking is organized in layers, each relying on the one below and hiding its details from the one above.

| Layer | Job | Examples |
| --- | --- | --- |
| Application | What the bytes mean | HTTP, DNS, SSH, TLS-wrapped protocols |
| Transport | Delivery between programs, identified by port | TCP, UDP, QUIC (over UDP) |
| Network | Delivery between machines, across networks | IPv4, IPv6 |
| Link | Delivery across one physical network | Ethernet, Wi-Fi |

Data from an application gets a TCP header, then an IP header, then an Ethernet header, and is sent as a **packet**. Each router along the way looks only at the IP header to decide where to forward it. At the destination the headers are removed in reverse order and the bytes are handed to the right program.

## 13.2 Addresses, ports and names

An **IP address** identifies a machine's network interface. IPv4 addresses are 32 bits, written as four bytes such as `192.0.2.10`; there are only about 4.3 billion of them, so most home and office devices share one public address through network address translation. IPv6 addresses are 128 bits, written in hex such as `2001:db8::10`. The address `127.0.0.1` (IPv6 `::1`) is **loopback**: it always means "this machine" and never leaves it.

A **port** is a 16-bit number that identifies a program on a machine. Servers listen on well-known ports, such as 443 for HTTPS and 22 for SSH; clients get a temporary port from the kernel. A connection is identified by four values: source address and port, destination address and port.

People use names, not numbers. The **Domain Name System** (DNS) translates names such as `example.com` into addresses. In C you call `getaddrinfo`, which consults DNS, the local `hosts` file and other sources, and returns a list of addresses ready to pass to `connect`. It handles IPv4 and IPv6 alike, so programs that use it work on both.

## 13.3 TCP and UDP

The two classic transport protocols make very different promises.

- **TCP** (Transmission Control Protocol) provides a reliable, ordered **byte stream** between two programs. It numbers every byte, retransmits lost packets, discards duplicates, and slows down when the network is congested. Setting up a connection takes a three-way handshake (SYN, SYN-ACK, ACK), one network round trip before any data flows. Web pages, email, file transfers and SSH use TCP.
- **UDP** (User Datagram Protocol) sends independent **datagrams** with no guarantees: they may be lost, duplicated or arrive out of order. In exchange it adds no handshake and no waiting for retransmissions. DNS queries, video calls, games and the QUIC protocol under HTTP/3 use UDP, building whatever reliability they need on top.

The most important property of TCP for programmers is that it is a stream, not a sequence of messages. If you send 100 bytes, the receiver may get them in one `recv` call, or in several, or merged with the next `send`. Message boundaries are your job: use a delimiter such as a newline, or put a length in front of each message.

## 13.4 The sockets API

A **socket** is the endpoint of a connection, represented by a file descriptor. A TCP server and client go through these steps:

| Server | Client |
| --- | --- |
| `socket()`: create the endpoint | `getaddrinfo()`: look up the server's address |
| `bind()`: attach it to an address and port | `socket()`: create the endpoint |
| `listen()`: start accepting connections | `connect()`: handshake with the server |
| `accept()`: wait for a client; returns a new descriptor for that connection | |
| `recv()`/`send()` (or `read()`/`write()`) | `send()`/`recv()` |
| `close()` | `close()` |

Addresses are passed as `struct sockaddr_in` (IPv4) or `struct sockaddr_in6` (IPv6), cast to the generic `struct sockaddr *`. Port numbers and IPv4 addresses inside these structs must be in **network byte order**, which is big-endian (Chapter 1). The functions `htons` and `htonl` ("host to network, short/long") convert, and `ntohs` and `ntohl` convert back. On a big-endian machine they do nothing; on x86-64 they swap bytes.

## 13.5 Worked example: an echo server and client

To keep the example self-contained, one program runs the server in a thread and the client in `main`, talking over loopback. The server upper-cases what it receives and sends it back.

```c
/* echo.c: a TCP server and client in one program, talking over loopback.
   The server thread upper-cases each line it receives and sends it back. */
#define _POSIX_C_SOURCE 200809L
#include <arpa/inet.h>
#include <ctype.h>
#include <netdb.h>
#include <netinet/in.h>
#include <pthread.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static int send_all(int fd, const char *buf, size_t n) {
    while (n > 0) {                          /* send may be partial, like write */
        ssize_t s = send(fd, buf, n, 0);
        if (s <= 0) return -1;
        buf += s;
        n -= (size_t)s;
    }
    return 0;
}

static void *server(void *arg) {
    int listener = *(int *)arg;
    int conn = accept(listener, NULL, NULL); /* wait for one client */
    char buf[256];
    ssize_t n;
    while ((n = recv(conn, buf, sizeof buf, 0)) > 0) {   /* 0: client closed */
        for (ssize_t i = 0; i < n; i++) buf[i] = (char)toupper((unsigned char)buf[i]);
        send_all(conn, buf, (size_t)n);
    }
    close(conn);
    return NULL;
}

int main(void) {
    /* 1. Server side: socket, bind to 127.0.0.1 on any free port, listen. */
    int listener = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in addr = {0};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(0);                         /* 0 = let the kernel choose */
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);    /* 127.0.0.1 */
    if (listener < 0 || bind(listener, (struct sockaddr *)&addr, sizeof addr) < 0 ||
        listen(listener, 8) < 0) {
        perror("server setup");
        return 1;
    }
    socklen_t len = sizeof addr;
    getsockname(listener, (struct sockaddr *)&addr, &len);
    char port[8];
    snprintf(port, sizeof port, "%d", ntohs(addr.sin_port));
    printf("server listening on 127.0.0.1:%s (port bytes in network order: %02x %02x)\n",
           port, ((unsigned char *)&addr.sin_port)[0], ((unsigned char *)&addr.sin_port)[1]);
    pthread_t t;
    pthread_create(&t, NULL, server, &listener);

    /* 2. Client side: resolve the name with getaddrinfo, then connect. */
    struct addrinfo hints = {0}, *res;
    hints.ai_family = AF_INET;
    hints.ai_socktype = SOCK_STREAM;
    int err = getaddrinfo("localhost", port, &hints, &res);
    if (err != 0) {
        fprintf(stderr, "getaddrinfo: %s\n", gai_strerror(err));
        return 1;
    }
    char ip[INET_ADDRSTRLEN];
    inet_ntop(AF_INET, &((struct sockaddr_in *)res->ai_addr)->sin_addr, ip, sizeof ip);
    printf("client: localhost resolved to %s\n", ip);
    int sock = socket(res->ai_family, res->ai_socktype, res->ai_protocol);
    if (sock < 0 || connect(sock, res->ai_addr, res->ai_addrlen) < 0) {
        perror("connect");
        return 1;
    }
    freeaddrinfo(res);

    /* 3. Talk: send each line and read the reply. */
    const char *lines[] = {"hello, network\n", "bytes in, bytes out\n"};
    for (int i = 0; i < 2; i++) {
        send_all(sock, lines[i], strlen(lines[i]));
        char reply[256];
        size_t got = 0, want = strlen(lines[i]);
        while (got < want) {                          /* TCP is a byte stream: */
            ssize_t n = recv(sock, reply + got, want - got, 0);   /* loop for all */
            if (n <= 0) break;
            got += (size_t)n;
        }
        printf("sent: %.*s  got: %.*s", (int)want - 1, lines[i], (int)got, reply);
    }
    close(sock);                                      /* server sees end of stream */
    pthread_join(t, NULL);
    close(listener);
    return 0;
}
```

```text
server listening on 127.0.0.1:39989 (port bytes in network order: 9c 35)
client: localhost resolved to 127.0.0.1
sent: hello, network  got: HELLO, NETWORK
sent: bytes in, bytes out  got: BYTES IN, BYTES OUT
```

Points to notice:

- Binding to port 0 asks the kernel for any free port; `getsockname` then tells us which one we got. Real servers bind to a fixed, published port.
- The port's bytes in the struct come out with the most significant byte first: port 39989 is 0x9C35, stored as `9c 35`. That is network byte order, the reverse of how x86-64 stores a native integer.
- The client used `getaddrinfo` to turn the name `localhost` into an address rather than hard-coding `127.0.0.1`. The same code would connect to any host name on the internet.
- Both sides loop on partial transfers. `send_all` loops until every byte is sent, and the client keeps calling `recv` until it has the whole reply, because TCP is a byte stream.
- When the client closes its socket, the server's `recv` returns 0, meaning the other side has finished, and the server thread exits cleanly.

## 13.6 Serving many clients

The server above handles one client and stops. Real servers handle thousands at once, in one of a few patterns:

- **A process per connection**: `fork` after `accept`. Simple and robust, since a crash affects only one client, but each process costs memory.
- **A thread per connection**, or a pool of worker threads fed by a queue (Chapter 12). Efficient for moderate numbers of clients.
- **An event loop**: one thread with non-blocking sockets and `epoll` (Linux), `kqueue` (BSD and macOS) or IOCP (Windows), reacting to whichever sockets are ready. This is how nginx, Redis and Node.js handle very many connections with little memory.

Production servers also set socket options such as `SO_REUSEADDR` (so a restarted server can bind its port immediately), apply timeouts so a stalled client cannot hold a connection forever, and treat every byte received as untrusted input.

## 13.7 Latency and the speed of light

Network performance is ruled by **latency** (how long one round trip takes) as much as by **bandwidth** (bytes per second). Light in optical fibre travels about 200,000 km per second, so a round trip between London and New York, about 5,600 km each way, cannot take less than roughly 56 ms, and real routes are longer. A connection inside one data centre takes well under a millisecond per round trip. Every protocol step that waits for a reply, such as the TCP handshake and the TLS handshake that HTTPS adds on top, multiplies this cost. That is why protocols such as TLS 1.3 and QUIC work hard to cut round trips, and why sending fewer, larger requests often beats sending many small ones.

## 13.8 Security in brief

Data crossing a network can be read or altered by anyone on the path. **TLS** (Transport Layer Security) encrypts and authenticates a TCP connection and is what puts the S in HTTPS. In C you use a library such as OpenSSL, BoringSSL or wolfSSL rather than writing cryptography yourself. Network code is also a prime attack surface: a server that copies a length from a packet into `memcpy` without checking it has the classic buffer overflow of Chapter 6, reachable from anywhere in the world.

## 13.9 Summary

- Networking is layered: link, network (IP), transport (TCP or UDP), application.
- Addresses identify machines, ports identify programs, DNS maps names to addresses.
- TCP gives a reliable ordered byte stream; UDP gives fast unreliable datagrams.
- Sockets are file descriptors: `socket`, `bind`, `listen`, `accept` on the server; `getaddrinfo`, `connect` on the client.
- Convert ports and addresses to network byte order; loop on partial sends and receives.
- Round-trip latency, bounded by the speed of light, often matters more than bandwidth.

## Exercises

1. Split `echo.c` into a separate server and client program that take the port as an argument. Connect to your server with `nc localhost PORT` as well.
2. Make the server handle many clients by forking a child for each accepted connection. Reap children with `waitpid(-1, NULL, WNOHANG)` or by ignoring `SIGCHLD`.
3. Design a length-prefixed protocol: each message is a 4-byte length in network byte order followed by the bytes. Write `send_msg` and `recv_msg` functions and test them with messages of 0 bytes, 1 byte and 1 MB.
4. Write a tiny HTTP client that connects to a web server on port 80, sends `GET / HTTP/1.0` with a `Host` header, and prints the status line of the response. (Use a site that still serves plain HTTP, or a local server such as `python3 -m http.server`.)
5. Rewrite the client to use `AF_UNSPEC` in `getaddrinfo` and try each returned address in turn until one connects. Test it against `localhost`, which may resolve to both `::1` and `127.0.0.1`.
6. (Harder) Rewrite the server as a single-threaded event loop using `poll` or `epoll`, handling at least 100 simultaneous clients.
