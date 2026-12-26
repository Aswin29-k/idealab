"""Illustrations and navigation labels for the CARE IDEA LAB visual design."""

from html import escape


NAV_ICONS = {
    "Home": "home", "Mission & Vision": "visibility", "Programs": "event",
    "Projects": "folder_open", "Problem Hub": "lightbulb", "Machinery": "precision_manufacturing",
    "Inventory": "inventory_2", "Contact": "mail",
}


def navigation_label(page):
    return f":material/{NAV_ICONS[page]}:  {page}"


BRAND_MARK = '''<svg xmlns="http://www.w3.org/2000/svg" width="330" height="72" viewBox="0 0 330 72">
<rect x="2" y="8" width="54" height="54" rx="15" fill="#63C9CA"/>
<g fill="none" stroke="#102B42" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round">
<path d="M15 44h27M20 40l7-16 13 12M24 25l-5-5m20 15 5-5"/>
<circle cx="28" cy="24" r="4"/><circle cx="40" cy="36" r="3"/></g>
<text x="69" y="34" font-family="Arial,sans-serif" font-size="25" font-weight="700" fill="#FFFFFF">CARE IDEA LAB</text>
<text x="70" y="54" font-family="Arial,sans-serif" font-size="11" letter-spacing="2" fill="#9CDDD9">ENGINEERING SPACE</text></svg>'''


HOME_HERO = '''<svg xmlns="http://www.w3.org/2000/svg" width="920" height="340" viewBox="0 0 920 340">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#102B42"/><stop offset="1" stop-color="#167681"/></linearGradient>
  <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#A8EEEA" stroke-opacity=".09"/></pattern>
  <radialGradient id="glow"><stop stop-color="#63C9CA" stop-opacity=".34"/><stop offset="1" stop-color="#63C9CA" stop-opacity="0"/></radialGradient>
</defs>
<rect width="920" height="340" rx="25" fill="url(#bg)"/>
<rect x="470" width="425" height="340" fill="url(#grid)"/>
<circle cx="690" cy="166" r="190" fill="url(#glow)"/>
<g fill="none" stroke="#8BE5DF" stroke-width="1.4">
  <circle cx="694" cy="169" r="132" opacity=".35"/><circle cx="694" cy="169" r="105" opacity=".6"/>
  <circle cx="694" cy="169" r="71" opacity=".5" stroke-dasharray="4 6"/>
  <path d="M548 207l70-40 76 2 73-54 67 17M694 169l21 79 76 33M694 169l-21-81-50-29" opacity=".75"/>
  <path d="M618 167l55-79 94 27 24 166-173-114 97 81 52-133" opacity=".35"/>
  <circle cx="694" cy="169" r="15" fill="#63C9CA"/><circle cx="618" cy="167" r="8" fill="#DDF6F4"/>
  <circle cx="767" cy="115" r="8" fill="#DDF6F4"/><circle cx="715" cy="248" r="7" fill="#63C9CA"/>
</g>
<rect x="38" y="34" width="215" height="30" rx="15" fill="#205867" stroke="#63C9CA"/>
<g font-family="Arial,sans-serif">
<text x="53" y="54" font-size="12" font-weight="700" letter-spacing="1" fill="#BDF4EE">INNOVATION WORKSPACE</text>
<text x="38" y="126" font-size="44" font-weight="700" fill="#FFFFFF">Build the next</text>
<text x="38" y="177" font-size="44" font-weight="700" fill="#DDF6F4">useful thing.</text>
<text x="40" y="226" font-size="17" fill="#E4F3F4">Explore ideas, design prototypes and turn</text>
<text x="40" y="250" font-size="17" fill="#E4F3F4">engineering challenges into real solutions.</text>
<text x="40" y="306" font-size="11" font-weight="700" letter-spacing="2" fill="#8BE5DF">CARE IDEA LAB</text>
</g></svg>'''


MISSION_HERO = (HOME_HERO.replace("INNOVATION WORKSPACE", "OUR NORTH STAR")
                .replace("Build the next", "Make ideas")
                .replace("useful thing.", "matter.")
                .replace("Explore ideas, design prototypes and turn", "Connect practical learning, research and")
                .replace("engineering challenges into real solutions.", "meaningful engineering projects."))


def project_illustration(category):
    colors = ("#205575", "#187C85", "#287CB3", "#17354A")
    index = sum(category.encode("utf-8")) % len(colors)
    color = colors[index]
    label = escape(category.upper())
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="250" viewBox="0 0 480 250">
    <defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#102B42"/><stop offset="1" stop-color="{color}"/></linearGradient>
    <pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse"><path d="M22 0H0V22" fill="none" stroke="#A9E9E5" stroke-opacity=".13"/></pattern></defs>
    <rect width="480" height="250" rx="18" fill="url(#b)"/><rect width="480" height="250" rx="18" fill="url(#g)"/>
    <g fill="none" stroke="#8BE5DF" stroke-width="2"><circle cx="333" cy="118" r="76" opacity=".45"/>
    <path d="M257 118l76-76 76 76-76 76z M257 118h152 M333 42v152" opacity=".7"/>
    <circle cx="333" cy="118" r="34"/><circle cx="333" cy="118" r="7" fill="#63C9CA"/>
    <path d="M42 160h83l36-42h96M42 133h65l36-40h72" opacity=".65"/></g>
    <text x="22" y="32" font-family="Arial,sans-serif" font-size="11" font-weight="700" letter-spacing="1.5" fill="#BDF4EE">{label}</text>
    </svg>'''
