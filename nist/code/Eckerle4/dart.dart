// NIST's Eckerle4: nonlinear regression. Eckerle4.csv has NIST's numbers.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('Eckerle4.csv');
  final x = bl.col(data, 'x');
  // The model is written in BioLang: the engine calls it for every point.
  final model = bl.eval('|x, b| (b[0]/b[1]) * exp(-0.5 * ((x - b[2])/b[1])**2)');

  for (final start in [[1.5, 5.0, 450.0], [1.0, 10.0, 500.0]]) {
    final fit = bl.nls(x, bl.col(data, 'y'), model, start) as Map;
    print('parameters ${fit['params']}');
    print('standard errors ${fit['std_errors']}');
    print('residual sum of squares ${fit['rss']}');
  }
}
