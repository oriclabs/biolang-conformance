// NIST's Gauss1: nonlinear regression. Gauss1.csv has NIST's numbers.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('Gauss1.csv');
  final x = bl.col(data, 'x');
  // The model is written in BioLang: the engine calls it for every point.
  final model = bl.eval('|x, b| b[0]*exp(-b[1]*x) + b[2]*exp(-(x - b[3])**2 / b[4]**2) + b[5]*exp(-(x - b[6])**2 / b[7]**2)');

  for (final start in [[94.0, 0.0105, 99.0, 63.0, 25.0, 71.0, 180.0, 20.0], [97.0, 0.009, 100.0, 65.0, 20.0, 70.0, 178.0, 16.5]]) {
    final fit = bl.nls(x, bl.col(data, 'y'), model, start) as Map;
    print('parameters ${fit['params']}');
    print('standard errors ${fit['std_errors']}');
    print('residual sum of squares ${fit['rss']}');
  }
}
