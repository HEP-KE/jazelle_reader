#pragma once
#include <string_view>
#include "banks/AllBanks.hpp"

namespace jazelle
{
    template <typename T> inline constexpr std::string_view bank_name = "UNKNOWN";
    
    template<> inline constexpr std::string_view bank_name<MCHEAD>  = "MCHEAD";
    template<> inline constexpr std::string_view bank_name<MCPART>  = "MCPART";
    template<> inline constexpr std::string_view bank_name<MCPNT>   = "MCPNT";
    template<> inline constexpr std::string_view bank_name<PHPSUM>  = "PHPSUM";
    template<> inline constexpr std::string_view bank_name<PHCHRG>  = "PHCHRG";
    template<> inline constexpr std::string_view bank_name<PHKLUS>  = "PHKLUS";
    template<> inline constexpr std::string_view bank_name<PHWIC>   = "PHWIC";
    template<> inline constexpr std::string_view bank_name<PHCRID>  = "PHCRID";
    template<> inline constexpr std::string_view bank_name<PHKTRK>  = "PHKTRK";
    template<> inline constexpr std::string_view bank_name<PHKELID> = "PHKELID";
    template<> inline constexpr std::string_view bank_name<PHPOINT> = "PHPOINT";
    template<> inline constexpr std::string_view bank_name<PHKCHRG> = "PHKCHRG";
    template<> inline constexpr std::string_view bank_name<PHKMC1>  = "PHKMC1";
    template<> inline constexpr std::string_view bank_name<PHBM>    = "PHBM";
    template<> inline constexpr std::string_view bank_name<PHEVCL>  = "PHEVCL";
    template<> inline constexpr std::string_view bank_name<MCBEAM>  = "MCBEAM";
    template<> inline constexpr std::string_view bank_name<PHVXOV>  = "PHVXOV";
    template<> inline constexpr std::string_view bank_name<PHVXOVHIT> = "PHVXOVHIT";
    template<> inline constexpr std::string_view bank_name<PHWMC>   = "PHWMC";
    template<> inline constexpr std::string_view bank_name<PHWMCPAIR> = "PHWMCPAIR";
}