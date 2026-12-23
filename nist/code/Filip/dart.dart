// NIST's Filip: linear regression. Filip.csv has NIST's numbers.
// Its columns x2 and on are the powers of x.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('Filip.csv');
  final fit = bl.lm('y ~ x + x2 + x3 + x4 + x5 + x6 + x7 + x8 + x9 + x10', data) as Map;

  print('coefficients ${fit['coefficients']}');
  print('standard errors ${fit['std_errors']}');
  print('R squared ${fit['r_squared']}');
  print('F statistic ${fit['f_statistic']}');
}
