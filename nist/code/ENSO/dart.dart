// NIST's ENSO: nonlinear regression. ENSO.csv has NIST's numbers.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('ENSO.csv');
  final x = bl.col(data, 'x');
  // The model is written in BioLang: the engine calls it for every point.
  final model = bl.eval('|x, b| b[0] + b[1]*cos(2*3.141592653589793*x/12) + b[2]*sin(2*3.141592653589793*x/12) + b[4]*cos(2*3.141592653589793*x/b[3]) + b[5]*sin(2*3.141592653589793*x/b[3]) + b[7]*cos(2*3.141592653589793*x/b[6]) + b[8]*sin(2*3.141592653589793*x/b[6])');

  for (final start in [[10.0, 3.0, 0.5, 44.0, -1.5, 0.5, 26.0, -0.1, 1.5], [11.0, 3.0, 0.5, 40.0, -0.7, -1.3, 25.0, -0.3, 1.4]]) {
    final fit = bl.nls(x, bl.col(data, 'y'), model, start) as Map;
    print('parameters ${fit['params']}');
    print('standard errors ${fit['std_errors']}');
    print('residual sum of squares ${fit['rss']}');
  }
}
