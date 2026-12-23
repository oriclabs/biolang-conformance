// NIST's Rat43: nonlinear regression. Rat43.csv has NIST's numbers.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('Rat43.csv');
  final x = bl.col(data, 'x');
  // The model is written in BioLang: the engine calls it for every point.
  final model = bl.eval('|x, b| b[0] / ((1 + exp(b[1] - b[2]*x))**(1/b[3]))');

  for (final start in [[700.0, 5.0, 0.75, 1.3], [100.0, 10.0, 1.0, 1.0]]) {
    final fit = bl.nls(x, bl.col(data, 'y'), model, start) as Map;
    print('parameters ${fit['params']}');
    print('standard errors ${fit['std_errors']}');
    print('residual sum of squares ${fit['rss']}');
  }
}
