// NIST's NoInt1: linear regression. NoInt1.csv has NIST's numbers.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('NoInt1.csv');
  final fit = bl.lm('y ~ x - 1', data) as Map;

  print('coefficients ${fit['coefficients']}');
  print('standard errors ${fit['std_errors']}');
  print('R squared ${fit['r_squared']}');
}
