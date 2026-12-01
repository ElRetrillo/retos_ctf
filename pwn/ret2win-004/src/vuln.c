#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

void vault_unlock(void) {
    FILE *f = fopen("/app/flag.txt", "r");
    if (!f) {
        f = fopen("flag.txt", "r");
    }
    puts("Vault unlocked!");
    if (!f) {
        puts("FLAG: local flag.txt not found.");
    } else {
        char flag[128];
        if (fgets(flag, sizeof(flag), f)) {
            printf("FLAG: %s\n", flag);
        }
        fclose(f);
    }
    fflush(stdout);
    exit(0);
}

void handle_packet(void) {
    char packet[40];
    puts("Enter raw packet:");
    fflush(stdout);
    ssize_t n = read(0, packet, 128);
    if (n > 0) {
        printf("Received %zd bytes.\n", n);
    }
    fflush(stdout);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    handle_packet();
    puts("Session finished normally.");
    return 0;
}
