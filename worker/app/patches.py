import re

scripts_patches = [
    # enable refresh button for gizmos (custom GPTs and projects)
    re.compile(r'(=![$\w]+\.some\([$\w]+=>[$\w]+\.getAudioAssetPointers\([$\w]+\)\.length>0\))&&![$\w]+&&![$\w]+'),
    # enable refresh button for messages with photo
    re.compile(r'(return [\w$=|?!(\[\]]+\?\([$\w]+=)[$\w]+(\?[$\w]+\.jsx\([$\w]+,\{messages:[$\w]+,onModelSelect:[$\w]+}\))'),
    # enable edit button for messages with research
    re.compile(r'(=)\([$\w]+=\([$\w]+=[$\w]+==null\?void 0:[$\w]+\.metadata\)==null\?void 0:[$\w]+\.system_hints\)==null\?void 0:[$\w]+\.includes\([$\w]+\.Research\)'),
    # enable edit button for messages with photo
    re.compile(r'(=)[$\w]+\.some\([$\w]+=>[$\w]+\.content\.content_type===[$\w]+\.MultimodalText\)'),
]
