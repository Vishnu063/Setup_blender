"""Reusable low-cost native EEVEE look development. No imported textures.

Apply to shot copies only. Object-level overrides prevent shared geometry
from recolouring faces, signs, story props or the private character master.
"""
import bpy

# Noise scale, contrast (relative to original albedo), physical bump distance.
RECIPES = {
    'plaster': (3.4, .18, .012),
    'stone': (7.0, .22, .009),
    'wood': (5.0, .23, .006),
    'cloth': (24.0, .14, .0025),
    'metal': (16.0, .10, .0015),
}

def surface_variant(material, recipe, moving=False, strength=1.0):
    """Return a new material or None for non-Principled/cel-only materials."""
    if recipe not in RECIPES or not 0 < strength <= 1:
        raise ValueError('Unknown surface recipe or invalid strength')
    if not material or not material.use_nodes:
        return None
    source = next((n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if source is None or source.inputs['Base Color'].is_linked or source.inputs['Normal'].is_linked:
        return None  # do not overwrite a face decal, existing look graph or texture
    m = material.copy()
    m.name = f'V6 {recipe} {material.name}'
    tree = m.node_tree
    n, link = tree.nodes.new, tree.links.new
    p = next(x for x in tree.nodes if x.type == 'BSDF_PRINCIPLED')
    scale, contrast, distance = RECIPES[recipe]
    base = tuple(p.inputs['Base Color'].default_value)
    # Generated coordinates follow the moving costume; position on static sets
    # produces consistent scale across different sized objects.
    coord = n('ShaderNodeTexCoord').outputs['Generated'] if moving else n('ShaderNodeNewGeometry').outputs['Position']
    if recipe == 'wood':
        stretch = n('ShaderNodeVectorMath')
        stretch.operation = 'MULTIPLY'
        stretch.inputs[1].default_value = (.26, 4.5, 7.0)
        link(coord, stretch.inputs[0])
        coord = stretch.outputs['Vector']
    noise = n('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = 2
    noise.inputs['Roughness'].default_value = .63
    link(coord, noise.inputs['Vector'])
    ramp = n('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = .22
    ramp.color_ramp.elements[0].color = tuple(c*(1-contrast*strength) for c in base[:3])+(1,)
    ramp.color_ramp.elements[1].position = .78
    ramp.color_ramp.elements[1].color = tuple(min(1,c*(1+contrast*.6*strength)) for c in base[:3])+(1,)
    link(noise.outputs['Fac'], ramp.inputs[0])
    link(ramp.outputs[0], p.inputs['Base Color'])
    bump = n('ShaderNodeBump')
    bump.inputs['Strength'].default_value = strength*.34
    bump.inputs['Distance'].default_value = distance
    link(noise.outputs['Fac'], bump.inputs['Height'])
    link(bump.outputs[0], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = {'wood':.68,'metal':.43,'cloth':.87,'stone':.81,'plaster':.86}[recipe]
    # Actual directional lights model these non-emissive surfaces. Never
    # route luminous props or lettering through this function.
    if 'Emission Strength' in p.inputs and not p.inputs['Emission Strength'].is_linked:
        p.inputs['Emission Strength'].default_value = .035
    return m

def apply_surfaces(objects, classify, strength=1.0):
    """classify(object) -> (recipe, moving) or None; skip protected objects."""
    cache = {}
    modified = []
    skipped = []
    for ob in objects:
        choice = classify(ob)
        if ob.type != 'MESH' or not choice or not ob.active_material or not len(ob.material_slots):
            continue
        recipe, moving = choice
        original = ob.active_material
        key = (original.name, recipe, moving)
        if key not in cache:
            cache[key] = surface_variant(original, recipe, moving, strength)
        m = cache[key]
        if m is None:
            skipped.append(ob.name)
            continue
        # Respect multi-slot mesh and active slot, never edit shared mesh data.
        slot = ob.material_slots[ob.active_material_index]
        slot.link = 'OBJECT'
        slot.material = m
        modified.append(ob.name)
    return {'modified':modified,'skipped_existing_shaders':skipped,
            'variants':sum(m is not None for m in cache.values())}
