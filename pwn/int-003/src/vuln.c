#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static void print_flag(void) {
    FILE *f = fopen("/app/flag.txt", "r");
    if (!f) {
        f = fopen("flag.txt", "r");
    }
    if (!f) {
        puts("Compra aprobada (flag.txt local no encontrado).");
        return;
    }
    char flag[128];
    if (fgets(flag, sizeof(flag), f)) {
        printf("Licencia emitida! Flag: %s\n", flag);
    }
    fclose(f);
}

int main(void) {
    int32_t balance = 1000;
    int32_t price = 500000;
    int32_t qty = 0;

    printf("SecureCorp License Store\n");
    printf("Saldo disponible: %d créditos | Precio por licencia: %d créditos\n", balance, price);
    printf("Cantidad de licencias a comprar: ");
    fflush(stdout);

    if (scanf("%d", &qty) != 1) {
        puts("Entrada numérica inválida.");
        return 1;
    }

    if (qty <= 0) {
        puts("Error: la cantidad debe ser mayor que cero.");
        return 1;
    }

    int32_t total = qty * price;
    printf("Total calculado (int32_t): %d créditos\n", total);

    if (total <= balance) {
        balance -= total;
        printf("Compra exitosa. Nuevo saldo: %d\n", balance);
        print_flag();
    } else {
        puts("Saldo insuficiente.");
    }
    return 0;
}
