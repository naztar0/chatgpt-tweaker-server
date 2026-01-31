import re

scripts_patches = [
    # enable regenerate button for gizmos (only custom GPTs)
    re.compile(r'(\([$\w]+==null\?void 0:[$\w]+.slice\(0,)4(\)\)==="g-)p-(")'),
    # enable edit button for messages with research
    re.compile(r'(=)\([$\w]+=\([$\w]+=[$\w]+==null\?void 0:[$\w]+\.metadata\)==null\?void 0:[$\w]+\.system_hints\)==null\?void 0:[$\w]+\.includes\([$\w]+\.Research\)'),
    # enable edit button for messages with agents
    re.compile(r'(=)\([$\w]+=\([$\w]+=[$\w]+==null\?void 0:[$\w]+\.metadata\)==null\?void 0:[$\w]+\.system_hints\)==null\?void 0:[$\w]+\.includes\([$\w]+\.Agent\)'),
    # enable edit button for messages with photo
    re.compile(r'(function [$\w]+\([$\w]+\)\{return )[$\w]+\.content\.content_type===[$\w]+\.MultimodalText'),
]
