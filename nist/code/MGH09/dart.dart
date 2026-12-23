// NIST's MGH09: nonlinear regression. MGH09.csv has NIST's numbers.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('MGH09.csv');
  final x = bl.col(data, 'x');
  // The model is written in BioLang: the engine calls it for every point.
  final model = bl.eval('|x, b| b[0] * (x**2 + x*b[1]) / (x**2 + x*b[2] + b[3])');

  for (final start in [[0.25, 0.39, 0.415, 0.39], [25.0, 39.0, 41.5, 39.0]]) {
    final fit = bl.nls(x, bl.col(data, 'y'), model, start) as Map;
    print('parameters ${fit['params']}');
    print('standard errors ${fit['std_errors']}');
    print('residual sum of squares ${fit['rss']}');
  }
}
