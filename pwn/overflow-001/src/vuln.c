#include <stdio.h>
#include <stdlib.h>

static void print_flag(void) {
    FILE *f = fopen("/app/flag.txt", "r");
    if (!f) {
        f = fopen("flag.txt", "r");
    }
    if (!f) {
        puts("Acceso concedido (flag.txt local no encontrado).");
        return;
    }
    char flag[128];
    if (fgets(flag, sizeof(flag), f)) {
        printf("Acceso concedido! Flag: %s\n", flag);
    }
    fclose(f);
}

int main(void) {
    struct {
        char buf[32];
        volatile int authorized;
    } frame;

    frame.authorized = 0;

    printf("SecureCorp Access Terminal\n");
    printf("Ingresa tu clave de operador: ");
    fflush(stdout);

    if (!fgets(frame.buf, 128, stdin)) {
        return 1;
    }

    printf("Estado authorized = 0x%08x\n", frame.authorized);
    if (frame.authorized != 0) {
        print_flag();
    } else {
        puts("Acceso denegado.");
    }
    return 0;
}
