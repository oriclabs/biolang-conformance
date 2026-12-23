// NIST's Michelso: summary statistics. Michelso.csv has NIST's numbers.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('Michelso.csv');
  final y = (bl.col(data, 'y') as List).cast<num>();
  final m = bl.mean(y) as double;
  final d = [for (final v in y) v - m];
  final products = [for (var i = 1; i < d.length; i++) d[i] * d[i - 1]];
  final squares = [for (final v in d) v * v];

  print('mean $m');
  print('standard deviation ${bl.stdev(y)}');
  print('autocorrelation ${(bl.sum(products) as num) / (bl.sum(squares) as num)}');
}
