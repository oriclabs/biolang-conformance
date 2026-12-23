/* Reads each file of jobs.txt with the C library and saves the rows as JSON.
 * sample.h and json.h are the small helpers of BioLang's C samples. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "sample.h"

int main(void) {
    uint64_t bl = open_session();
    char *source = read_file("variants.bl"), *jobs = read_file("jobs.txt");
    json_free(eval(bl, source));
    for (char *line = jobs; line && *line;) {
        char *next = strchr(line, '\n');
        if (next) *next++ = 0;
        char *kind = line, *path = strchr(kind, '\t');
        *path++ = 0;
        char *out = strchr(path, '\t');
        *out++ = 0;
        char *reference = strchr(out, '\t');
        *reference++ = 0;

        Text args = {0};
        text_printf(&args, "[");
        text_string(&args, path);
        if (!strcmp(kind, "cram")) {
            text_printf(&args, ", {\"reference\": ");
            text_string(&args, reference);
            text_printf(&args, "}");
        }
        text_printf(&args, "]");
        char reader[16], failure[64] = "";
        snprintf(reader, sizeof reader, "read_%s", kind);
        Json *found = try_call(bl, reader, args.data, failure);
        FILE *file = fopen(out, "wb");
        if (!found) {
            fprintf(file, "{\"error\": \"%s\"}", failure);
        } else {
            Json *rows = found;
            if (!strcmp(kind, "vcf"))
                rows = call_on(bl, "variant_rows", found, "");
            else if (strstr("sam bam cram", kind))
                rows = call_on(bl, "select", found, ", \"qname\", \"flag\", \"rname\", \"pos\", \"mapq\", \"cigar\", \"rnext\", \"pnext\", \"tlen\", \"seq\", \"qual\"");
            char *text = to_wire(rows);
            fprintf(file, "{\"rows\": %s}", text);
            free(text);
            if (rows != found) json_free(rows);
            json_free(found);
        }
        fclose(file);
        free(args.data);
        line = next;
    }
    return 0;
}
