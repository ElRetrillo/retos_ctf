#include <stdio.h>
#include <string.h>

static void load_secret(char *dst, size_t len) {
    memset(dst, 0, len);
    FILE *f = fopen("/app/flag.txt", "r");
    if (!f) {
        f = fopen("flag.txt", "r");
    }
    if (f) {
        if (fgets(dst, (int)len, f)) {
            dst[strcspn(dst, "\r\n")] = '\0';
        }
        fclose(f);
    } else {
        snprintf(dst, len, "EclipSec{local_placeholder}");
    }
}

int main(void) {
    char secret_flag[64];
    char user_buf[192];

    load_secret(secret_flag, sizeof(secret_flag));

    printf("SecureCorp Diagnostic Logger\n");
    printf("Mensaje de telemetría: ");
    fflush(stdout);

    if (!fgets(user_buf, sizeof(user_buf), stdin)) {
        return 1;
    }
    user_buf[strcspn(user_buf, "\r\n")] = '\0';

    printf("Log registrado -> ");
    printf(user_buf);
    printf("\n");
    return 0;
}
