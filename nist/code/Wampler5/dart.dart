// NIST's Wampler5: linear regression. Wampler5.csv has NIST's numbers.
// Its columns x2 and on are the powers of x.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('Wampler5.csv');
  final fit = bl.lm('y ~ x + x2 + x3 + x4 + x5', data) as Map;

  print('coefficients ${fit['coefficients']}');
  print('standard errors ${fit['std_errors']}');
  print('R squared ${fit['r_squared']}');
  print('F statistic ${fit['f_statistic']}');
}
