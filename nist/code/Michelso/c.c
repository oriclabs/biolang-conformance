/* NIST's Michelso: summary statistics. Michelso.csv has NIST's numbers. */
/* sample.h and json.h are the small helpers of BioLang's C samples. */
#include <stdio.h>

#include "sample.h"

int main(void) {
    uint64_t bl = open_session();
    Json *data = call(bl, "read_csv", "[\"Michelso.csv\"]");
    char *y = to_wire(call_on(bl, "col", data, ", \"y\""));
    double m = jnum(callf(bl, "mean", "[%s]", y));
    Json *values = json_parse(y);
    Text products = {0}, squares = {0};
    for (size_t i = 0; i < jlen(values); i++) {
        double d = jnum(jat(values, i)) - m;
        text_printf(&squares, "%s%.17g", i ? ", " : "", d * d);
        if (i) text_printf(&products, "%s%.17g", i > 1 ? ", " : "", d * (jnum(jat(values, i - 1)) - m));
    }
    double above = jnum(callf(bl, "sum", "[[%s]]", products.data));
    double below = jnum(callf(bl, "sum", "[[%s]]", squares.data));

    printf("mean %.17g\n", m);
    printf("standard deviation %s\n", to_wire(callf(bl, "stdev", "[%s]", y)));
    printf("autocorrelation %.17g\n", above / below);
    return 0;
}
