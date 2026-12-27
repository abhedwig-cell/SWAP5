module mod_macropore_matrix_zone_view
  use, intrinsic :: iso_fortran_env, only: real64
  use mod_soil_water_solver_contract, only: soil_water_physical_state_t
  implicit none
  private

  type, public :: matrix_saturated_zone_view_t
    logical :: valid=.false.
    logical :: active=.false.
    integer :: top_node=1
    integer :: bottom_node=0
    real(real64) :: groundwater_level_cm=0.0_real64
  end type matrix_saturated_zone_view_t

  type, public :: matrix_perched_zone_view_t
    logical :: valid=.false.
    logical :: active=.false.
    integer :: top_node=1
    integer :: bottom_node=0
    logical :: partial_top_active=.false.
    real(real64) :: water_level_cm=0.0_real64
    real(real64) :: bottom_level_cm=0.0_real64
    real(real64),allocatable :: water_level_gradient(:)
  end type matrix_perched_zone_view_t

  public :: derive_matrix_saturated_zone_view
  public :: derive_matrix_perched_zone_view
contains

  subroutine derive_matrix_saturated_zone_view(matrix,z,dz,view)
    type(soil_water_physical_state_t),intent(in)::matrix
    real(real64),intent(in)::z(:),dz(:)
    type(matrix_saturated_zone_view_t),intent(out)::view
    integer::n,ic
    real(real64)::gwl,upper,lower

    view=matrix_saturated_zone_view_t()
    n=matrix%active_nodes
    if(n<=0 .or. size(z)/=n .or. size(dz)/=n .or. any(dz<=0.0_real64))return
    if(.not.allocated(matrix%pressure_head) .or. .not.allocated(matrix%water_content))return
    if(size(matrix%pressure_head)/=n .or. size(matrix%water_content)/=n)return

    gwl=matrix%groundwater_level
    view%groundwater_level_cm=gwl
    view%top_node=1
    view%bottom_node=0
    view%active=.false.

    lower=z(n)-0.5_real64*dz(n)
    ! CALCGWL publishes999when the matrix water table is below the profile.
    ! That diagnostic denotes absence, never a fully saturated surface level.
    if(gwl>998.0_real64)then
      view%valid=.true.
      return
    endif
    if(gwl<=lower+1.0e-10_real64)then
      view%valid=.true.
      return
    end if

    upper=z(1)+0.5_real64*dz(1)
    if(gwl>=upper-1.0e-10_real64)then
      view%active=.true.
      view%top_node=1
      view%bottom_node=n
      view%valid=.true.
      return
    end if

    do ic=1,n
      upper=z(ic)+0.5_real64*dz(ic)
      lower=z(ic)-0.5_real64*dz(ic)
      if(gwl<=upper+1.0e-10_real64 .and. gwl>lower+1.0e-10_real64)then
        view%active=.true.
        view%top_node=ic
        view%bottom_node=n
        view%valid=.true.
        return
      end if
    end do
  end subroutine derive_matrix_saturated_zone_view

  subroutine derive_matrix_perched_zone_view(matrix,theta_s,z,dz,matrix_view,critical_under_saturated_volume_cm,view,surface_connection)
    type(soil_water_physical_state_t),intent(in)::matrix
    real(real64),intent(in)::theta_s(:),z(:),dz(:),critical_under_saturated_volume_cm
    type(matrix_saturated_zone_view_t),intent(in)::matrix_view
    type(matrix_perched_zone_view_t),intent(out)::view
    logical,intent(in),optional::surface_connection
    logical::connect_surface

    integer::n,ic,scan_start,bottom_seed,node,npegwl
    real(real64)::bottom_level,water_level
    logical::flsat,found

    view=matrix_perched_zone_view_t()
    connect_surface=.false.
    if(present(surface_connection))connect_surface=surface_connection
    n=matrix%active_nodes
    if(n<=1 .or. critical_under_saturated_volume_cm<0.0_real64)return
    if(size(theta_s)/=n .or. size(z)/=n .or. size(dz)/=n .or. any(dz<=0.0_real64))return
    if(any(z(1:n-1)<=z(2:n)))return
    if(.not.matrix_view%valid)return
    if(.not.allocated(matrix%pressure_head) .or. .not.allocated(matrix%water_content))return
    if(size(matrix%pressure_head)/=n .or. size(matrix%water_content)/=n)return

    allocate(view%water_level_gradient(n));view%water_level_gradient=0.0_real64

    ! Exact 4.3.1 CALCGWL/MACROSTATE carrier semantics, represented as a
    ! recomputable hydraulic view. A whole-profile saturated state has no
    ! separate perched groundwater table.
    if(matrix_view%active .and. matrix_view%top_node==1)then
      view%valid=.true.
      return
    end if

    if(matrix_view%active)then
      scan_start=max(1,matrix_view%top_node-1)
    else
      scan_start=n
    end if

    found=.false.
    bottom_seed=0
    do ic=scan_start,1,-1
      if(matrix%pressure_head(ic)>=0.0_real64)then
        bottom_seed=ic
        found=.true.
        exit
      end if
    end do
    if(.not.found)then
      view%valid=.true.
      return
    end if

    ! A saturated bottom compartment without an ordinary groundwater zone is
    ! inconsistent with the bounded carrier reconstructed here.
    if(bottom_seed>=n)return

    bottom_level=perched_bottom_level(bottom_seed)
    node=node_for_level(bottom_seed,bottom_level)
    if(node<1 .or. node>n)return
    view%bottom_node=node
    view%bottom_level_cm=bottom_level

    flsat=.true.
    water_level=999.0_real64
    npegwl=-1
    do while(flsat .and. node>1)
      node=node-1
      if(matrix%pressure_head(node)<0.0_real64)then
        call advance_water_table(node,critical_under_saturated_volume_cm,flsat,water_level,npegwl)
      end if
    end do

    if(flsat)then
      if(matrix%pressure_head(1)>0.0_real64)then
        if(matrix%ponding_depth<1.0e-8_real64)then
          water_level=min(z(1)+matrix%pressure_head(1),matrix%ponding_depth)
          if(z(1)+matrix%pressure_head(1)<matrix%ponding_depth)view%water_level_gradient(1)=1.0_real64
        else
          water_level=matrix%ponding_depth
        end if
      else
        water_level=0.0_real64
      end if
      npegwl=1
    end if
    if(npegwl<1 .or. npegwl>n)return

    ! Exact active B1.11 MACRORATE code is:
    !   ICpTpPerZon = NPeGwl
    ! The historic "+ 1" and ICpSatPeGwl alternatives are commented out.
    ! SATFLOW always applies the PeGwl-derived saturation fraction in CpTpZon.
    view%top_node=npegwl
    view%partial_top_active=.true.

    if(view%top_node<1 .or. view%top_node>n)return
    if(view%bottom_node<view%top_node)return
    view%water_level_cm=water_level
    view%active=.true.
    view%valid=.true.

  contains

    real(real64) function node_spacing(node_index) result(distance)
      integer,intent(in)::node_index
      if(node_index<1 .or. node_index>=n)then
        distance=0.0_real64
      else
        distance=abs(z(node_index)-z(node_index+1))
      end if
    end function node_spacing

    integer function node_for_level(seed,level) result(level_node)
      integer,intent(in)::seed
      real(real64),intent(in)::level
      integer::j
      j=max(seed-2,1)
      do while(z(j)-0.5_real64*dz(j)>level .and. j<n)
        j=j+1
      end do
      level_node=min(max(j,1),n)
    end function node_for_level

    real(real64) function ordinary_water_level(node_index) result(level)
      integer,intent(in)::node_index
      real(real64)::distance,bottom
      level=0.0_real64
      bottom=z(node_index)-0.5_real64*dz(node_index)
      view%water_level_gradient=0.0_real64
      if(node_index<n .and. matrix%pressure_head(node_index+1)>=0.0_real64)then
        distance=node_spacing(node_index)
        if(distance<=0.0_real64)return
        level=z(node_index+1)+matrix%pressure_head(node_index+1) / &
             (matrix%pressure_head(node_index+1)-matrix%pressure_head(node_index))*distance
        view%water_level_gradient(node_index)=matrix%pressure_head(node_index+1)*distance / &
             (matrix%pressure_head(node_index+1)-matrix%pressure_head(node_index))**2
        view%water_level_gradient(node_index+1)=-matrix%pressure_head(node_index)*distance / &
             (matrix%pressure_head(node_index+1)-matrix%pressure_head(node_index))**2
      else
        if(bottom-matrix%pressure_head(node_index)>bottom.and.bottom-matrix%pressure_head(node_index)<z(node_index)) &
          view%water_level_gradient(node_index)=-1.0_real64
        level=bottom-matrix%pressure_head(node_index)
        level=min(z(node_index),max(bottom,level))
      end if
    end function ordinary_water_level

    real(real64) function perched_bottom_level(node_index) result(level)
      integer,intent(in)::node_index
      real(real64)::distance,bottom
      level=0.0_real64
      bottom=z(node_index)-0.5_real64*dz(node_index)
      if(node_index<n .and. matrix%pressure_head(node_index+1)<=0.0_real64)then
        distance=node_spacing(node_index)
        if(distance<=0.0_real64)return
        level=z(node_index+1)+matrix%pressure_head(node_index+1) / &
             (matrix%pressure_head(node_index+1)-matrix%pressure_head(node_index))*distance
      else
        level=bottom+matrix%pressure_head(node_index)
        level=min(z(node_index),max(bottom,level))
      end if
    end function perched_bottom_level

    subroutine advance_water_table(node_index,critical_volume,still_saturated,level,level_node)
      integer,intent(inout)::node_index
      real(real64),intent(in)::critical_volume
      logical,intent(inout)::still_saturated
      real(real64),intent(out)::level
      integer,intent(out)::level_node
      integer::j
      real(real64)::total_under_saturated
      logical::found_saturated

      total_under_saturated=0.0_real64
      found_saturated=.false.
      j=node_index
      do while(total_under_saturated<critical_volume .and. .not.found_saturated .and. j>0)
        total_under_saturated=total_under_saturated + &
             max(0.0_real64,theta_s(j)-matrix%water_content(j))*dz(j)
        if(matrix%pressure_head(j)>-1.0e-7_real64)found_saturated=.true.
        j=j-1
      end do

      if((j==0.and.(.not.connect_surface.or..not.found_saturated)).or. &
         total_under_saturated>critical_volume-1.0e-8_real64)then
        still_saturated=.false.
        level=ordinary_water_level(node_index)
        level_node=node_for_level(node_index,level)
      else if(found_saturated)then
        node_index=j+1
      end if
    end subroutine advance_water_table

  end subroutine derive_matrix_perched_zone_view

end module mod_macropore_matrix_zone_view
