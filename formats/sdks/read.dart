// Reads each file of jobs.txt with the Dart package and saves the rows as JSON.
import 'dart:convert';
import 'dart:io';

import 'package:biolang/biolang.dart';

const sam = ['qname', 'flag', 'rname', 'pos', 'mapq', 'cigar', 'rnext', 'pnext', 'tlen', 'seq', 'qual'];

Object? rows(Session bl, String kind, String path, String reference) {
  if (kind == 'vcf') return bl.call('variant_rows', [bl.readVcf(path)]);
  var table = switch (kind) {
    'sam' => bl.readSam(path),
    'bam' => bl.readBam(path),
    'cram' => bl.readCram(path, {'reference': reference}),
    'fasta' => bl.readFasta(path),
    _ => bl.readFastq(path),
  } as BlTable;
  if (['sam', 'bam', 'cram'].contains(kind)) table = bl.select(table, sam.first, sam.sublist(1));
  return {'columns': table.columns, 'rows': table.rows};
}

void main() {
  final bl = BioLang.open().session();
  bl.eval(File('variants.bl').readAsStringSync());
  for (final line in File('jobs.txt').readAsStringSync().trim().split('\n')) {
    final [kind, path, out, reference] = line.split('\t');
    Map<String, Object?> result;
    try {
      result = {'rows': rows(bl, kind, path, reference)};
    } on BioLangException catch (e) {
      result = {'error': e.toString()};
    }
    File(out).writeAsStringSync(jsonEncode(result, toEncodable: (value) => value.toString()));
  }
}
