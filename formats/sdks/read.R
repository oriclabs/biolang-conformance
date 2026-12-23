# Reads each file of jobs.txt with the R package and saves the rows as JSON.
library(biolang)

SAM <- c("qname", "flag", "rname", "pos", "mapq", "cigar", "rnext", "pnext", "tlen", "seq", "qual")
bl_eval(paste(readLines("variants.bl"), collapse = "\n"))

rows <- function(kind, path, reference) {
  if (kind == "vcf") {
    # JSON has no infinity: write it as text.
    text <- function(q) if (is.numeric(q) && !is.finite(q) && !(is.na(q) && !is.nan(q))) as.character(q) else q
    return(lapply(bl_call("variant_rows", bl$read_vcf(path)), function(v) { if (!is.null(v[[6]])) v[[6]] <- text(v[[6]]); v }))
  }
  table <- switch(kind, sam = bl$read_sam(path), bam = bl$read_bam(path), fasta = bl$read_fasta(path),
                  fastq = bl$read_fastq(path), cram = bl$read_cram(path, list(reference = reference)))
  if (kind %in% c("sam", "bam", "cram")) table <- do.call(bl$select, c(list(table), SAM))
  # A column of sequences is a list of them: each as plain text.
  columns <- lapply(table, function(x) if (is.list(x)) vapply(x, function(s) if (is.null(s)) "" else as.character(unclass(s)), "") else x)
  list(columns = I(names(table)), by_column = lapply(unname(columns), I))
}

for (job in strsplit(readLines("jobs.txt", encoding = "UTF-8"), "\t", fixed = TRUE)) {
  result <- tryCatch(list(rows = rows(job[1], job[2], job[4])), error = function(e) list(error = conditionMessage(e)))
  text <- jsonlite::toJSON(result, auto_unbox = TRUE, digits = NA, null = "null", na = "null")
  writeLines(enc2utf8(text), job[3], useBytes = TRUE)
}
