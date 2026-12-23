// NIST's NoInt2: linear regression. NoInt2.csv has NIST's numbers.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('NoInt2.csv');
  final fit = bl.lm('y ~ x - 1', data) as Map;

  print('coefficients ${fit['coefficients']}');
  print('standard errors ${fit['std_errors']}');
  print('R squared ${fit['r_squared']}');
}
