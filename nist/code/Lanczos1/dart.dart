// NIST's Lanczos1: nonlinear regression. Lanczos1.csv has NIST's numbers.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('Lanczos1.csv');
  final x = bl.col(data, 'x');
  // The model is written in BioLang: the engine calls it for every point.
  final model = bl.eval('|x, b| b[0]*exp(-b[1]*x) + b[2]*exp(-b[3]*x) + b[4]*exp(-b[5]*x)');

  for (final start in [[0.5, 0.7, 3.6, 4.2, 4.0, 6.3], [1.2, 0.3, 5.6, 5.5, 6.5, 7.6]]) {
    final fit = bl.nls(x, bl.col(data, 'y'), model, start) as Map;
    print('parameters ${fit['params']}');
    print('standard errors ${fit['std_errors']}');
    print('residual sum of squares ${fit['rss']}');
  }
}
