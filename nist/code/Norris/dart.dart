// NIST's Norris: linear regression. Norris.csv has NIST's numbers.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('Norris.csv');
  final fit = bl.lm(bl.col(data, 'x'), bl.col(data, 'y')) as Map;

  print('coefficients ${fit['intercept']} ${fit['slope']}');
  print('standard error of the slope ${fit['std_error']}');
  print('R squared ${fit['r_squared']}');
}
