"""Mechanical original-SWAP431 heat extraction plus additive boundary response.

Only writes the caller's separate destination. No original tree modification.
The legacy numeric dispatch and TriDag call stay unchanged. DeVries and the
matrix assembly have one owner shared by the old path and the additive API.
"""
from pathlib import Path
import argparse
import hashlib
import json


def sha(data):
    return hashlib.sha256(data).hexdigest()


def patch_temperature(source):
    def line_start(text):
        return source.rfind('\n', 0, source.index(text)) + 1

    a = line_start('! calculation of coefficients for node = 1')
    b = line_start('! solve for vector tsoil')
    assembly = source[a:b]
    c = line_start('! calculate nodal heat capacity and thermal conductivity')
    d = line_start('! --- calculate new temperature profile')
    coefficients = source[c:d]
    e = line_start('subroutine DeVries (iTask, theta, HeaCap, HeaCon)')
    f = source.index('\n', source.index('end subroutine DeVries', e)) + 1
    devries = source[e:f]
    snow_a = line_start('Rosnw     = 170.d0')
    snow_b = line_start('TeTop = (Tsoil(1) + apar*tav)')
    snow_contact = source[snow_a:snow_b]
    assert assembly.count('thomf(i) = heacap(i) * tmpold(i) - thoma(i) * TeTop') == 1
    assert coefficients.count('call DeVries(2, theave, heacap, heacnd)') == 1
    helpers = '''
    subroutine assemble_temperature_numeric_system(numnod,dt,dz,disnod,heacap,heacon,heacnd,tmpold, &
         swtopbhea,swbotbhea,TeTop,QTtop,TeBot,thoma,thomb,thomc,thomf)
      integer, intent(in) :: numnod,swtopbhea,swbotbhea
      real(8), intent(in) :: dt,dz(:),disnod(:),heacap(:),heacon(:),heacnd(:),tmpold(:)
      real(8), intent(in) :: TeTop,QTtop,TeBot
      real(8), intent(out) :: thoma(:),thomb(:),thomc(:),thomf(:)
      integer :: i
      real(8) :: heaconbot,qhbot
''' + assembly + '''
    end subroutine assemble_temperature_numeric_system

    subroutine prepare_temperature_numeric_coefficients(numnod,theave,heacap,heacnd,heacon)
      integer,intent(in)::numnod
      real(8),intent(in)::theave(:)
      real(8),intent(out)::heacap(:),heacnd(:),heacon(:)
''' + coefficients + '''
    end subroutine prepare_temperature_numeric_coefficients

''' + devries.replace('only: numlay, layer', 'only: numlay, layer, numnod') + '''
    subroutine prepare_original_snow_contact(ssnow,dz,heacon,apar)
      implicit none
      real(8),intent(in)::ssnow,dz(:)
      real(8),intent(inout)::heacon(:)
      real(8),intent(out)::apar
      real(8)::Rosnw,heaconsnw,dzsnw
''' + snow_contact + '''
    end subroutine prepare_original_snow_contact
'''
    result = source[:a] + '''
            call assemble_temperature_numeric_system(numnod,dt,dz,disnod,heacap,heacon,heacnd,tmpold, &
                 swtopbhea,swbotbhea,TeTop,QTtop,TeBot,thoma,thomb,thomc,thomf)

''' + source[b:]
    result = result.replace(coefficients,
        '            call prepare_temperature_numeric_coefficients(numnod,theave,heacap,heacnd,heacon)\n\n', 1)
    result = result.replace(devries, '', 1)
    result = result.replace(snow_contact, '               call prepare_original_snow_contact(ssnow,dz,heacon,apar)\n', 1)
    fragment = Path(__file__).with_name('thermal_response.inc').read_text()
    split = fragment.index('subroutine prepare_original_temperature_response')
    declarations, procedures = fragment[:split], fragment[split:]
    declarations += '''
    public :: prepare_original_temperature_response,query_original_temperature_response
    public :: trial_original_temperature_response
    public :: prepare_current_original_temperature_response,commit_original_temperature_response
'''
    result = result.replace('   contains\n', declarations + '\n   contains\n', 1)
    result = result.replace('   subroutine temperature_analytic(task)',
        helpers + '\n' + procedures + '\n   subroutine temperature_analytic(task)', 1)
    assert result.count('subroutine DeVries (iTask, theta, HeaCap, HeaCon)') == 1
    return result


def generate(original, destination):
    original, destination = Path(original), Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    t = (original / 'temperature.f90').read_text()
    tr = (original / 'tridag.f90').read_text()
    # Native archive plus DEC conversion does not change either of these files.
    # Refuse unrelated solver bodies before mechanical replacement.
    if sha(t.encode()) != 'eace46766912d2cf5f0345ee1de8dafe40ec6b36d6adc616bcacf3a4e759825d':
        raise ValueError('Unexpected original temperature.f90 source')
    if sha(tr.encode()) != 'fe6a6bffd2666cf460099407330ab61027c8f0cb120c99d81d72244c8668d072':
        raise ValueError('Unexpected original tridag.f90 source')
    patched = patch_temperature(t)
    appended = tr + Path(__file__).with_name('thermal_tridag.inc').read_text()
    (destination / 'temperature.f90').write_text(patched, newline='\n')
    (destination / 'tridag.f90').write_text(appended, newline='\n')
    receipt = {'scope': 'ORIGINAL_SWAPR431_ADDITIVE_THERMAL_RESPONSE',
        'native_time_scheme': 'backward Euler', 'original_directory': str(original.resolve()),
        'original_normalized_sha256': {'temperature.f90': sha(t.encode()), 'tridag.f90': sha(tr.encode())},
        'generated_sha256': {'temperature.f90': sha(patched.encode()), 'tridag.f90': sha(appended.encode())}}
    (destination / 'THERMAL_PATCH.json').write_text(json.dumps(receipt, indent=2) + '\n')
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('original', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    print(json.dumps(generate(args.original, args.destination), indent=2))
