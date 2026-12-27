program test_matrix_zone_view_owner
  use, intrinsic :: iso_fortran_env, only: real64, int64
  use mod_soil_water_solver_contract, only: soil_water_physical_state_t
  use mod_macropore_matrix_zone_view, only: matrix_saturated_zone_view_t, matrix_perched_zone_view_t, &
       derive_matrix_saturated_zone_view, derive_matrix_perched_zone_view
  implicit none
  type(soil_water_physical_state_t)::matrix, copied
  type(matrix_saturated_zone_view_t)::sat, invalid_sat
  type(matrix_perched_zone_view_t)::perch, plus, minus
  real(real64),parameter::z(4)=[-.5_real64,-1.5_real64,-2.5_real64,-3.5_real64],dz(4)=1._real64
  real(real64),parameter::theta_s(4)=.4_real64, eps=1.e-6_real64
  integer::i
  call derive_matrix_saturated_zone_view(matrix,z,dz,sat)
  call assert_true(.not.sat%valid,'empty-state')
  matrix%active_nodes=4
  call derive_matrix_saturated_zone_view(matrix,z,dz,sat)
  call assert_true(.not.sat%valid,'missing-arrays')
  allocate(matrix%pressure_head(4),matrix%water_content(4));matrix%pressure_head=-1._real64;matrix%water_content=.2_real64
  copied=matrix
  call derive_matrix_saturated_zone_view(matrix,z,[1._real64,0._real64,1._real64,1._real64],sat)
  call assert_true(.not.sat%valid,'zero-thickness')
  call saturate('sentinel-absent',999._real64,.false.,1,0)
  call saturate('below-profile',-5._real64,.false.,1,0)
  call saturate('profile-bottom',-4._real64,.false.,1,0)
  call saturate('whole-profile',0._real64,.true.,1,4)
  call derive_matrix_perched_zone_view(matrix,theta_s,z,dz,sat,.1_real64,perch)
  call inactive_perch('whole-profile-no-separate-perch')
  call saturate('partial-profile',-2.2_real64,.true.,3,4)
  call saturate('exact-cell-face',-2._real64,.true.,3,4)
  call saturate('ordinary-bottom-absent',999._real64,.false.,1,0)
  call derive_matrix_perched_zone_view(matrix,theta_s,z,dz,invalid_sat,.1_real64,perch)
  call assert_true(.not.perch%valid,'invalid-ordinary-view')
  call derive_matrix_perched_zone_view(matrix,theta_s,z,dz,sat,-.1_real64,perch)
  call assert_true(.not.perch%valid,'negative-threshold')
  call derive_matrix_perched_zone_view(matrix,theta_s,z(4:1:-1),dz,sat,.1_real64,perch)
  call assert_true(.not.perch%valid,'reversed-grid')
  matrix%pressure_head=-1._real64
  call derive_matrix_perched_zone_view(matrix,theta_s,z,dz,sat,.1_real64,perch)
  call inactive_perch('dry-no-perch')
  matrix%pressure_head(4)=.25_real64
  call derive_matrix_perched_zone_view(matrix,theta_s,z,dz,sat,.1_real64,perch)
  call assert_true(.not.perch%valid,'inconsistent-bottom-saturation')
  matrix%pressure_head=[-.75_real64,.25_real64,-.25_real64,-1._real64]
  matrix%water_content=[.2_real64,.4_real64,.2_real64,.2_real64]
  call derive_matrix_perched_zone_view(matrix,theta_s,z,dz,sat,.1_real64,perch)
  call active_perch('single-perched-zone',2,2,-1.25_real64,-2._real64,[.25_real64,.75_real64,0._real64,0._real64])
  copied=matrix
  do i=1,2
    matrix%pressure_head(i)=copied%pressure_head(i)+eps
    call derive_matrix_perched_zone_view(matrix,theta_s,z,dz,sat,.1_real64,plus)
    matrix%pressure_head(i)=copied%pressure_head(i)-eps
    call derive_matrix_perched_zone_view(matrix,theta_s,z,dz,sat,.1_real64,minus)
    matrix%pressure_head(i)=copied%pressure_head(i)
    call assert_true(plus%valid.and.minus%valid.and.plus%top_node==2.and.minus%top_node==2,'local-gradient-branch')
    call assert_true(abs((plus%water_level_cm-minus%water_level_cm)/(2*eps)-perch%water_level_gradient(i))<1.e-8_real64, &
         'independent-centered-gradient')
  end do
  call assert_true(all(matrix%pressure_head==copied%pressure_head).and.all(matrix%water_content==copied%water_content), &
       'input-copy-unchanged')
  call saturate('ordinary-bottom-and-perch',-3.2_real64,.true.,4,4)
  matrix%pressure_head(4)=.25_real64
  call derive_matrix_perched_zone_view(matrix,theta_s,z,dz,sat,.1_real64,perch)
  call active_perch('perched-above-ordinary',2,2,-1.25_real64,-2._real64,[.25_real64,.75_real64,0._real64,0._real64])
  call saturate('surface-perch-ordinary-absent',999._real64,.false.,1,0)
  matrix%pressure_head=[.2_real64,-1._real64,-1._real64,-1._real64];matrix%water_content=[.4_real64,.2_real64,.2_real64,.2_real64]
  matrix%ponding_depth=0._real64
  call derive_matrix_perched_zone_view(matrix,theta_s,z,dz,sat,.1_real64,perch)
  call active_perch('surface-partial',1,1,-.3_real64,-1.5_real64+1._real64/1.2_real64,[1._real64,0._real64,0._real64,0._real64])
  matrix%ponding_depth=.1_real64
  call derive_matrix_perched_zone_view(matrix,theta_s,z,dz,sat,.1_real64,perch)
  call active_perch('surface-pond',1,1,.1_real64,-1.5_real64+1._real64/1.2_real64,[0._real64,0._real64,0._real64,0._real64])
  matrix%ponding_depth=0._real64;matrix%pressure_head=[.1_real64,-.01_real64,.2_real64,-1._real64]
  matrix%water_content=[.4_real64,.399_real64,.4_real64,.2_real64]
  call derive_matrix_perched_zone_view(matrix,theta_s,z,dz,sat,.01_real64,perch,surface_connection=.false.)
  call active_perch('thin-unsaturated-gap-no-surface',2,3,-2.5_real64+.2_real64/.21_real64, &
       -3.5_real64+1._real64/1.2_real64,[0._real64,.2_real64/.21_real64**2,.01_real64/.21_real64**2,0._real64])
  call derive_matrix_perched_zone_view(matrix,theta_s,z,dz,sat,.01_real64,perch,surface_connection=.true.)
  call active_perch('thin-unsaturated-gap-surface-connected',1,3,-.4_real64,-3.5_real64+1._real64/1.2_real64, &
       [1._real64,0._real64,0._real64,0._real64])
  write(*,'(a)')'MATRIX_ZONE_VIEW_STANDALONE_OWNER_PASS'
contains
  subroutine assert_true(ok,label)
    logical,intent(in)::ok
    character(*),intent(in)::label
    if(.not.ok)then
      write(*,'(a)')'FAIL '//label
      stop 1
    end if
    write(*,'(a)')'PASS '//label
  end subroutine
  subroutine saturate(label,gwl,active,top,bottom)
    character(*),intent(in)::label
    real(real64),intent(in)::gwl
    logical,intent(in)::active
    integer,intent(in)::top,bottom
    matrix%groundwater_level=gwl
    call derive_matrix_saturated_zone_view(matrix,z,dz,sat)
    call assert_true(sat%valid.and.(sat%active.eqv.active).and.sat%top_node==top.and.sat%bottom_node==bottom.and. &
         sat%groundwater_level_cm==gwl,label)
    write(*,'(a,1x,l1,2(1x,i0),1x,z16.16)')'SAT',sat%active,sat%top_node,sat%bottom_node,transfer(sat%groundwater_level_cm,0_int64)
  end subroutine
  subroutine inactive_perch(label)
    character(*),intent(in)::label
    call assert_true(perch%valid.and..not.perch%active.and..not.perch%partial_top_active,label)
    call assert_true(allocated(perch%water_level_gradient),'inactive-gradient-allocation')
    call assert_true(all(perch%water_level_gradient==0._real64),'inactive-gradient-zero')
  end subroutine
  subroutine active_perch(label,top,bottom,water,bottom_level,gradient)
    character(*),intent(in)::label
    integer,intent(in)::top,bottom
    real(real64),intent(in)::water,bottom_level,gradient(4)
    call assert_true(perch%valid.and.perch%active.and.perch%partial_top_active.and.perch%top_node==top.and. &
         perch%bottom_node==bottom,label)
    call assert_true(abs(perch%water_level_cm-water)<1.e-12_real64.and.abs(perch%bottom_level_cm-bottom_level)<1.e-12_real64, &
         'perched-level-independent-oracle')
    call assert_true(allocated(perch%water_level_gradient),'perched-gradient-allocation')
    call assert_true(all(abs(perch%water_level_gradient-gradient)<1.e-12_real64),'perched-gradient-independent-oracle')
    write(*,'(a,2(1x,i0),6(1x,z16.16))')'PERCH',perch%top_node,perch%bottom_node,transfer(perch%water_level_cm,0_int64), &
      transfer(perch%bottom_level_cm,0_int64),transfer(perch%water_level_gradient,[0_int64],4)
  end subroutine
end program
