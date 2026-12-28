"""Run the rigorous verification with standard-library Python."""
import rest_certificate as first
import rest_four as extension

first.certify_pair()
first.certify()
extension.prove()
print('Exact rational bounds reproduced for two, three and four voltage readings.')
print('Two readings   11.3306114667 to 11.3306114668 mV')
print('Three readings   5.9695947178 to 5.9695947179 mV for H from 2 to 2.3 s')
for case in extension.CASES:
    print('Four readings and full history  ',case[-2],'to',case[-1],'mV for H =',case[0],'s')
