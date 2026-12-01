"""Generate a visibly synthetic, non-LinkedIn fixture for offline testing."""
from pathlib import Path
import json

PEOPLE = {
 "a": ("Demo Person A", "Former Principal", "Demonstration Academy Network", "Delhi", "Former school principal advising K12 institutions on curriculum and partner programs", "Our school network has evaluated B2B partnership pilots with education consultants."),
 "b": ("Demo Person B", "Education Consultant", "Demo School Advisory", "Pune", "Education adviser working with independent schools on vendor selection and partnerships", "District schools could benefit from practical institutional purchasing workflows."),
 "c": ("Demo Person C", "School Director", "Demo Model School", "Bengaluru", "Director responsible for school improvement and procurement decisions", "A clear decision maker map helps partnership outreach."),
 "d": ("Demo Person D", "Software Engineer", "Generic Software Studio", "Hyderabad", "Builds mobile apps for unrelated consumer products", "Interesting B2B marketing angle."),
 "e": ("Demo Person E", "School Trustee", "Example Education Trust", "Jaipur", "Trustee overseeing multiple K-12 schools and educational access projects", "Trustees need evidence of student outcomes before approving partnerships."),
 "f": ("Demo Person F", "Institutional Partnerships Manager", "Example Learning Company", "Mumbai", "Builds partnerships with school administrators and education consultants", "Partnership teams should understand how schools select vendors."),
 "g": ("Demo Person G", "Retail Marketing Executive", "Sample Retail Group", "Chennai", "Handles retail customer acquisition for a consumer chain", "Marketing is changing quickly."),
 "h": ("Demo Person H", "Education Entrepreneur", "Demo Learning Network", "Lucknow", "Founded a school leadership and collaboration initiative across several institutions", "School ecosystem relationships are essential for successful B2B programs."),
 "i": ("Demo Person I", "Career Guidance Adviser", "Example Education Services", "Kolkata", "Advises students and school leadership on career guidance programs", "Counselor input can improve schools' adoption decisions."),
 "j": ("Demo Person J", "Content Creator", "Sample Entertainment Network", "Noida", "Creates entertainment content and travel videos", "I am just exploring the discussion."),
}
POSTS = [
 ("2026-11-30", "How K12 B2B Sales teams can build responsible partnerships with school directors and education advisors.", ["a", "b", "c", "d", "e"]),
 ("2026-11-29", "K12 B2B Sales: What school trustees need from institutional solution providers before a pilot.", ["e", "f", "g", "h"]),
 ("2026-11-28", "Discussion of K12 B2B Sales and how education consultants can help school networks evaluate outcomes.", ["a", "b", "h", "i"]),
 ("2026-11-27", "K12 B2B Sales strategies for learning and career discovery services across different schools.", ["c", "f", "i", "j"]),
 ("2026-11-25", "Building trust in K12 B2B Sales with school leadership and authentic institutional relationships.", ["a", "e", "f", "h"]),
]
posts=[]
for i,(date,snippet,ids) in enumerate(POSTS,1):
    comments=[]
    for key in ids:
        name,role,organization,location,summary,comment=PEOPLE[key]
        comments.append({"name":name,"profile_url":f"https://example.org/edxso/test-profiles/{key}","role":role,"organization":organization,"location":location,"profile_summary":summary,"comment":comment})
    posts.append({"post_url":f"https://example.org/edxso/test-post-{i}","author":f"Demo Author {i}","date":date,"snippet":snippet,"comments":comments})
fixture={"source_mode":"synthetic_test","dataset_notice":"All names, posts, organizations and links are synthetic placeholders on the reserved example.org domain. Nothing is collected from LinkedIn.","posts":posts}
out=Path(__file__).resolve().parents[1]/"data"/"synthetic_fixture.json"
out.write_text(json.dumps(fixture,indent=2),encoding="utf-8")
print(out)
