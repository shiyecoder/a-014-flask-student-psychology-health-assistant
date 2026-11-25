# -*- coding: utf-8 -*-
"""系统管理路由 - 菜单管理、角色管理"""
from flask import Blueprint, request
from models import db, Menu, Role, RoleMenu
from utils.auth import login_required, admin_required
from utils.response import success, error

bp = Blueprint('system', __name__)


# ========== 菜单管理 ==========

@bp.route('/menu/list', methods=['GET'])
@admin_required
def menu_list():
    """获取所有菜单列表"""
    menus = Menu.query.order_by(Menu.sort_order).all()
    return success([m.to_dict() for m in menus])


@bp.route('/menu/user', methods=['GET'])
@login_required
def user_menus():
    """获取当前用户的菜单（根据角色）"""
    user_role = request.user_role
    # 查找角色
    role = Role.query.filter_by(code=user_role).first()
    if not role:
        return success([])

    # 查找角色关联的菜单
    role_menu_ids = [rm.menu_id for rm in RoleMenu.query.filter_by(role_id=role.id).all()]
    menus = Menu.query.filter(
        Menu.id.in_(role_menu_ids),
        Menu.status == 1, Menu.visible == 1
    ).order_by(Menu.sort_order).all()

    # 构建树形结构
    menu_list = [m.to_dict() for m in menus]
    tree = _build_menu_tree(menu_list, 0)
    return success(tree)


def _build_menu_tree(menus, parent_id):
    """构建菜单树"""
    tree = []
    for m in menus:
        if m['parentId'] == parent_id:
            children = _build_menu_tree(menus, m['id'])
            if children:
                m['children'] = children
            tree.append(m)
    return tree


@bp.route('/menu/create', methods=['POST'])
@bp.route('/menu', methods=['POST'], strict_slashes=False)
@admin_required
def create_menu():
    """创建菜单"""
    data = request.get_json()
    menu = Menu(
        name=data.get('name', ''),
        path=data.get('path', ''),
        component=data.get('component', ''),
        icon=data.get('icon', ''),
        parent_id=data.get('parentId', 0),
        sort_order=data.get('sortOrder', 0),
        visible=data.get('visible', 1),
        status=data.get('status', 1)
    )
    db.session.add(menu)
    db.session.commit()
    return success(menu.to_dict(), '创建成功')


@bp.route('/menu/<int:menu_id>', methods=['PUT'])
@admin_required
def update_menu(menu_id):
    """更新菜单"""
    menu = Menu.query.get(menu_id)
    if not menu:
        return error('菜单不存在')
    data = request.get_json()
    menu.name = data.get('name', menu.name)
    menu.path = data.get('path', menu.path)
    menu.component = data.get('component', menu.component)
    menu.icon = data.get('icon', menu.icon)
    menu.parent_id = data.get('parentId', menu.parent_id)
    menu.sort_order = data.get('sortOrder', menu.sort_order)
    menu.visible = data.get('visible', menu.visible)
    menu.status = data.get('status', menu.status)
    db.session.commit()
    return success(menu.to_dict(), '更新成功')


@bp.route('/menu/<int:menu_id>', methods=['DELETE'])
@admin_required
def delete_menu(menu_id):
    """删除菜单"""
    # 检查是否有子菜单
    children = Menu.query.filter_by(parent_id=menu_id).count()
    if children > 0:
        return error('请先删除子菜单')
    menu = Menu.query.get(menu_id)
    if not menu:
        return error('菜单不存在')
    RoleMenu.query.filter_by(menu_id=menu_id).delete()
    db.session.delete(menu)
    db.session.commit()
    return success(msg='删除成功')


# ========== 角色管理 ==========

@bp.route('/role/list', methods=['GET'])
@admin_required
def role_list():
    """获取角色列表"""
    roles = Role.query.order_by(Role.id).all()
    return success([r.to_dict() for r in roles])


@bp.route('/role/create', methods=['POST'])
@bp.route('/role', methods=['POST'], strict_slashes=False)
@admin_required
def create_role():
    """创建角色"""
    data = request.get_json()
    code = data.get('code', '').strip()
    if not code:
        return error('角色编码不能为空')
    if Role.query.filter_by(code=code).first():
        return error('角色编码已存在')
    role = Role(
        name=data.get('name', ''),
        code=code,
        description=data.get('description', ''),
        status=data.get('status', 1)
    )
    db.session.add(role)
    db.session.commit()
    return success(role.to_dict(), '创建成功')


@bp.route('/role/<int:role_id>', methods=['PUT'])
@admin_required
def update_role(role_id):
    """更新角色"""
    role = Role.query.get(role_id)
    if not role:
        return error('角色不存在')
    data = request.get_json()
    role.name = data.get('name', role.name)
    role.description = data.get('description', role.description)
    role.status = data.get('status', role.status)
    db.session.commit()
    return success(role.to_dict(), '更新成功')


@bp.route('/role/<int:role_id>', methods=['DELETE'])
@admin_required
def delete_role(role_id):
    """删除角色"""
    role = Role.query.get(role_id)
    if not role:
        return error('角色不存在')
    RoleMenu.query.filter_by(role_id=role_id).delete()
    db.session.delete(role)
    db.session.commit()
    return success(msg='删除成功')


@bp.route('/role/<int:role_id>/menus', methods=['GET'])
@admin_required
def get_role_menus(role_id):
    """获取角色的菜单ID列表"""
    menu_ids = [rm.menu_id for rm in RoleMenu.query.filter_by(role_id=role_id).all()]
    return success(menu_ids)


@bp.route('/role/<int:role_id>/menus', methods=['PUT'])
@admin_required
def assign_role_menus(role_id):
    """为角色分配菜单"""
    role = Role.query.get(role_id)
    if not role:
        return error('角色不存在')
    data = request.get_json()
    menu_ids = data.get('menuIds', [])

    # 删除旧的关联
    RoleMenu.query.filter_by(role_id=role_id).delete()
    # 添加新关联
    for mid in menu_ids:
        rm = RoleMenu(role_id=role_id, menu_id=mid)
        db.session.add(rm)
    db.session.commit()
    return success(msg='分配成功')
