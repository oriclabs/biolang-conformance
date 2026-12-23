// NIST's Nelson: nonlinear regression. Nelson.csv has NIST's numbers.
// NIST fits the logarithm of y, the column log_y.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('Nelson.csv');
  final x1 = bl.col(data, 'x1') as List, x2 = bl.col(data, 'x2') as List;
  final x = [for (var i = 0; i < x1.length; i++) [x1[i], x2[i]]];
  // The model is written in BioLang: the engine calls it for every point.
  final model = bl.eval('|x, b| b[0] - b[1]*x[0] * exp(-b[2]*x[1])');

  for (final start in [[2.5, 5e-09, -0.05], [2.0, 0.0001, -0.01]]) {
    final fit = bl.nls(x, bl.col(data, 'log_y'), model, start) as Map;
    print('parameters ${fit['params']}');
    print('standard errors ${fit['std_errors']}');
    print('residual sum of squares ${fit['rss']}');
  }
}
