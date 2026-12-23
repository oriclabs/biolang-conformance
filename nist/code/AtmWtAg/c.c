/* NIST's AtmWtAg: one-way analysis of variance. AtmWtAg.csv has NIST's numbers. */
/* sample.h and json.h are the small helpers of BioLang's C samples. */
#include <stdio.h>

#include "sample.h"

int main(void) {
    uint64_t bl = open_session();
    Json *data = call(bl, "read_csv", "[\"AtmWtAg.csv\"]");
    const char *groups[] = {"group1", "group2"};
    Text lists = {0};
    for (int i = 0; i < 2; i++)
        text_printf(&lists, "%s%s", i ? ", " : "", to_wire(callf(bl, "col", "[%s, \"%s\"]", to_wire(data), groups[i])));
    Json *result = callf(bl, "anova", "[[%s]]", lists.data);

    printf("degrees of freedom between %s\n", to_wire(jget(result, "df_between")));
    printf("degrees of freedom within %s\n", to_wire(jget(result, "df_within")));
    printf("sum of squares between %s\n", to_wire(jget(result, "ss_between")));
    printf("sum of squares within %s\n", to_wire(jget(result, "ss_within")));
    printf("F statistic %s\n", to_wire(jget(result, "f_statistic")));
    printf("R squared %s\n", to_wire(jget(result, "eta_squared")));
    return 0;
}
