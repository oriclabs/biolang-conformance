#!/bin/sh
# The answers of bcftools 1.23.1 and bedtools 2.31.1 for genome.bl. Run in the
# folder with the files. Mode "variants" needs bcftools, "intervals" bedtools.
V=HG002_GRCh38_1_22_v4.2.1_benchmark.vcf.gz
A=HG002_GRCh38_1_22_v4.2.1_benchmark_noinconsistent.bed
B=HG001_GRCh38_1_22_v4.2.1_benchmark.bed
one() {
  all=$(bcftools view -H -r "$1" "$V" | wc -l)
  het=$(bcftools view -H -r "$1" -i 'GT="het"' "$V" | wc -l)
  bcftools view -r "$1" -m2 -M2 "$V" -Ou | bcftools stats - | awk -F'\t' -v c="$1" -v all="$all" -v het="$het" '
    $1=="SN"&&$3=="number of records:"{r=$4} $1=="SN"&&$3=="number of SNPs:"{s=$4} $1=="SN"&&$3=="number of indels:"{i=$4} $1=="TSTV"{ts=$3;tv=$4}
    END{printf "%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d\n",c,all,all-r,s,i,ts,tv,het}'
}
case "$1" in
variants)
  for c in $(seq 1 22); do one "chr$c" > "/tmp/r$c" & [ $((c % 4)) = 0 ] && wait; done; wait
  for c in $(seq 1 22); do echo "variants	$(cat /tmp/r$c)"; done
  for r in chr1:1000000-2000000 chr6:29000000-33000000 chr7:117480000-117670000 chr13:32310000-32400000 chr17:43040000-43130000 chr17:7661779-7687538 chr19:44900000-44910000 chr22:42120000-42135000; do
    bcftools query -r "$r" -f '%POS\n' "$V" | awk -v r="$r" '{s+=$1} END{printf "regions\t%s\t%d\t%.0f\n",r,NR,s}'
  done ;;
intervals)
  sum() { awk -F'\t' -v n="$1" '{s+=$3-$2} END{printf "intervals\t%s\t%d\t%.0f\n",n,NR,s}'; }
  cut -f1-3 "$A" | sum hg002; cut -f1-3 "$B" | sum hg001
  bedtools intersect -a "$A" -b "$B" | sum intersect
  bedtools subtract -a "$A" -b "$B" | sum subtract
  bedtools merge -d 1000 -i "$A" | sum merge_1000 ;;
esac
