// NIST's SmLs07: one-way analysis of variance. SmLs07.csv has NIST's numbers.
import 'package:biolang/biolang.dart';

void main() {
  final bl = BioLang.open().session();
  final data = bl.readCsv('SmLs07.csv');
  final groups = ['group1', 'group2', 'group3', 'group4', 'group5', 'group6', 'group7', 'group8', 'group9'];
  final result = bl.anova([for (final g in groups) bl.col(data, g)]) as Map;

  print('degrees of freedom between ${result['df_between']}');
  print('degrees of freedom within ${result['df_within']}');
  print('sum of squares between ${result['ss_between']}');
  print('sum of squares within ${result['ss_within']}');
  print('F statistic ${result['f_statistic']}');
  print('R squared ${result['eta_squared']}');
}
