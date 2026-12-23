// NIST's Roszman1: nonlinear regression. Roszman1.csv has NIST's numbers.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('Roszman1.csv');
  final x = bl.col(data, 'x');
  // The model is written in BioLang: the engine calls it for every point.
  final model = bl.eval('|x, b| b[0] - b[1]*x - atan(b[2] / (x - b[3])) / 3.141592653589793');

  for (final start in [[0.2, -5e-06, 1200.0, -150.0], [0.1, -1e-05, 1000.0, -100.0]]) {
    final fit = bl.nls(x, bl.col(data, 'y'), model, start) as Map;
    print('parameters ${fit['params']}');
    print('standard errors ${fit['std_errors']}');
    print('residual sum of squares ${fit['rss']}');
  }
}
