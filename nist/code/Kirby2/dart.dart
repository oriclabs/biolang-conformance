// NIST's Kirby2: nonlinear regression. Kirby2.csv has NIST's numbers.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('Kirby2.csv');
  final x = bl.col(data, 'x');
  // The model is written in BioLang: the engine calls it for every point.
  final model = bl.eval('|x, b| (b[0] + b[1]*x + b[2]*x**2) / (1 + b[3]*x + b[4]*x**2)');

  for (final start in [[1.5, -0.15, 0.0025, -0.0015, 2e-05], [2.0, -0.1, 0.003, -0.001, 1e-05]]) {
    final fit = bl.nls(x, bl.col(data, 'y'), model, start) as Map;
    print('parameters ${fit['params']}');
    print('standard errors ${fit['std_errors']}');
    print('residual sum of squares ${fit['rss']}');
  }
}
