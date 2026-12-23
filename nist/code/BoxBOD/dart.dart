// NIST's BoxBOD: nonlinear regression. BoxBOD.csv has NIST's numbers.
// From the second start nls stops with an error: it finds no answer there.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('BoxBOD.csv');
  final x = bl.col(data, 'x');
  // The model is written in BioLang: the engine calls it for every point.
  final model = bl.eval('|x, b| b[0] * (1 - exp(-b[1]*x))');

  for (final start in [[100.0, 0.75], [1.0, 1.0]]) {
    final fit = bl.nls(x, bl.col(data, 'y'), model, start) as Map;
    print('parameters ${fit['params']}');
    print('standard errors ${fit['std_errors']}');
    print('residual sum of squares ${fit['rss']}');
  }
}
